from sqlalchemy.orm import Session

from app.repositories import task as task_repository
from app.repositories import project as project_repository
from app.models import Task
from app.schemas.task import TaskCreate, TaskUpdate

def get_tasks(session: Session, owner_id: int):
    return task_repository.get_tasks(session, owner_id)

def get_task(session: Session, task_id: int, owner_id: int):
    task = task_repository.get_task(session, task_id)

    if task is None:
        return None

    project = project_repository.get_project(session, task.project_id)

    if project is None:
        return None

    if project.owner_id != owner_id:
        return None

    return task

def create_task(session: Session, owner_id: int, task_data: TaskCreate):
    project = project_repository.get_project(session, task_data.project_id)

    if project is None:
        return None

    if project.owner_id != owner_id:
        return None

    task = Task(**task_data.model_dump())

    return task_repository.create_task(session, task)

def update_task(session: Session, task_id: int, owner_id: int, task_data: TaskUpdate):
    task = get_task(session, task_id, owner_id)

    if task is None:
        return None, "task_not_found"

    update_data = task_data.model_dump(exclude_unset=True)

    if "project_id" in update_data:
        project = project_repository.get_project(session, update_data["project_id"])

        if project is None:
            return None, "project_not_found"

        if project.owner_id != owner_id:
            return None, "project_not_found"

    task = task_repository.update_task(session, task, update_data)

    return task, None

def delete_task(session: Session, task_id: int, owner_id: int):
    task = get_task(session, task_id, owner_id)

    if task is None:
        return False

    task_repository.delete_task(session, task)

    return True

