from sqlalchemy.orm import Session

from app.repositories import project as project_repository
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.repositories import user as user_repository
from app.models import Project

def get_projects(session: Session, is_archived: bool | None = None):
    return project_repository.get_projects(session, is_archived)

def get_project(session: Session, project_id: int):
    return project_repository.get_project(session, project_id)

def get_project_tasks(session: Session, project_id: int):
    project = project_repository.get_project(session, project_id)

    if project is None:
        return None

    return project.tasks

def create_project(session: Session, project_data: ProjectCreate):
    owner = user_repository.get_user(session, project_data.owner_id)

    if owner is None:
        return None

    project = Project(**project_data.model_dump())

    return project_repository.create_project(session, project)

def update_project(session: Session, project_id: int, project_data: ProjectUpdate):
    project = project_repository.get_project(session, project_id)

    if project is None:
        return None, "project_not_found"

    update_data = project_data.model_dump(exclude_unset=True)

    if "owner_id" in update_data:
        owner = user_repository.get_user(session, update_data["owner_id"])

        if owner is None:
            return None, "user_not_found"

    project = project_repository.update_project(session, project, update_data)

    return project, None

def delete_project(session: Session, project_id: int):
    project = project_repository.get_project(session, project_id)

    if project is None:
        return False

    project_repository.delete_project(session, project)

    return True

