import json

from sqlalchemy.ext.asyncio import AsyncSession
from redis.exceptions import RedisError

from app.repositories import project as project_repository
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.models import Project
from app.core.redis import redis_client


PROJECTS_CACHE_TTL = 60

def _get_projects_cache_key(owner_id: int, is_archived: bool | None) -> str:
    if is_archived is None:
        archive_filter = 'all'
    else:
        archive_filter = str(is_archived).lower()

    return f'projects:{owner_id}:{archive_filter}'

async def _invalidate_projects_cache(owner_id: int) -> None:
    cache_pattern = f'projects:{owner_id}:*'

    try:
        keys = []

        async for key in redis_client.scan_iter(match=cache_pattern):
            keys.append(key)

        if keys:
            await redis_client.delete(*keys)
    except RedisError:
        pass

async def get_projects(session: AsyncSession, owner_id: int, is_archived: bool | None = None):
    cache_key = _get_projects_cache_key(owner_id, is_archived)

    try:
        cached_projects = await redis_client.get(cache_key)
    except RedisError:
        cached_projects = None

    if cached_projects is not None:
        return json.loads(cached_projects)

    projects = await project_repository.get_projects(session, owner_id, is_archived)

    projects_data = [ProjectResponse.model_validate(project).model_dump() for project in projects]

    try:
        await redis_client.setex(cache_key, PROJECTS_CACHE_TTL, json.dumps(projects_data))
    except RedisError:
        pass

    return projects

async def get_project(session: AsyncSession,project_id: int, owner_id: int):
    project = await project_repository.get_project(session, project_id)

    if project is None:
        return None

    if project.owner_id != owner_id:
        return None

    return project

async def get_project_tasks(session: AsyncSession, project_id: int, owner_id: int):
    project = await project_repository.get_project_with_tasks(session, project_id)

    if project is None:
        return None

    if project.owner_id != owner_id:
        return None

    return project.tasks

async def create_project(session: AsyncSession, owner_id: int, project_data: ProjectCreate):
    project = Project(**project_data.model_dump(), owner_id=owner_id)

    project = await project_repository.create_project(session, project)

    await _invalidate_projects_cache(owner_id)

    return project

async def update_project(session: AsyncSession, project_id: int, owner_id: int, project_data: ProjectUpdate):
    project = await get_project(session, project_id, owner_id)

    if project is None:
        return None, 'project_not_found'

    update_data = project_data.model_dump(exclude_unset=True)

    project = await project_repository.update_project(session, project, update_data)

    await _invalidate_projects_cache(owner_id)

    return project, None

async def delete_project(session: AsyncSession,project_id: int, owner_id: int):
    project = await get_project(session, project_id, owner_id)

    if project is None:
        return False

    await project_repository.delete_project(session, project)

    await _invalidate_projects_cache(owner_id)

    return True