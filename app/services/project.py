import json

from sqlalchemy.orm import Session
from redis.exceptions import RedisError

from app.repositories import project as project_repository
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.models import Project
from app.core.redis import redis_client


PROJECTS_CACHE_TTL = 60  # цикл жизни кэша в секундах

def _get_projects_cache_key(owner_id: int, is_archived: bool | None) -> str:

    if is_archived is None:
        archive_filter = 'all'
    else:
        archive_filter = str(is_archived).lower()

    return f"projects:{owner_id}:{archive_filter}"

def _invalidate_projects_cache(owner_id: int) -> None:
    cache_pattern = f"projects:{owner_id}:*"

    try:
        keys = list(redis_client.scan_iter(cache_pattern))

        if keys:
            redis_client.delete(*keys)
    except RedisError:
        pass



def get_projects(session: Session, owner_id: int, is_archived: bool | None = None):

    cache_key = _get_projects_cache_key(owner_id, is_archived)

    try:
        cached_projects = redis_client.get(cache_key)
    except RedisError:
        cached_projects = None

    if cached_projects is not None:
        return json.loads(cached_projects)

    projects = project_repository.get_projects(session, owner_id, is_archived)

    projects_data = [ProjectResponse.model_validate(project).model_dump() for project in projects]

    try:
        redis_client.setex(cache_key, PROJECTS_CACHE_TTL, json.dumps(projects_data))
    except RedisError:
        pass

    return projects

def get_project(session: Session, project_id: int, owner_id: int):
    project = project_repository.get_project(session, project_id)

    if project is None:
        return None

    if project.owner_id != owner_id:
        return None

    return project

def get_project_tasks(session: Session, project_id: int, owner_id: int):
    project = get_project(session, project_id, owner_id)

    if project is None:
        return None

    return project.tasks

def create_project(session: Session, owner_id: int, project_data: ProjectCreate):

    project = Project(**project_data.model_dump(), owner_id = owner_id)

    project = project_repository.create_project(session, project)

    _invalidate_projects_cache(owner_id)

    return project

def update_project(session: Session, project_id: int, owner_id: int, project_data: ProjectUpdate):
    project = get_project(session, project_id, owner_id)

    if project is None:
        return None, "project_not_found"

    update_data = project_data.model_dump(exclude_unset=True)

    project = project_repository.update_project(session, project, update_data)

    _invalidate_projects_cache(owner_id)

    return project, None

def delete_project(session: Session, project_id: int, owner_id: int):
    project = get_project(session, project_id, owner_id)

    if project is None:
        return False

    project_repository.delete_project(session, project)

    _invalidate_projects_cache(owner_id)

    return True

