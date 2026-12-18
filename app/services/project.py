from sqlalchemy.orm import Session

from app.repositories import project as project_repository
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.models import Project

def get_projects(session: Session, owner_id: int, is_archived: bool | None = None):
    return project_repository.get_projects(session, owner_id, is_archived)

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

    return project_repository.create_project(session, project)

def update_project(session: Session, project_id: int, owner_id: int, project_data: ProjectUpdate):
    project = get_project(session, project_id, owner_id)

    if project is None:
        return None, "project_not_found"

    update_data = project_data.model_dump(exclude_unset=True)

    project = project_repository.update_project(session, project, update_data)

    return project, None

def delete_project(session: Session, project_id: int, owner_id: int):
    project = get_project(session, project_id, owner_id)

    if project is None:
        return False

    project_repository.delete_project(session, project)

    return True

