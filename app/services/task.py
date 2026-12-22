from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import task as task_repository
from app.repositories import project as project_repository
from app.models import Task
from app.schemas.task import TaskCreate, TaskUpdate


async def get_tasks(session: AsyncSession, owner_id: int):
    return await task_repository.get_tasks(session, owner_id)

async def get_task(session: AsyncSession, task_id: int, owner_id: int):
    task = await task_repository.get_task(session, task_id)

    if task is None:
        return None

    project = await project_repository.get_project(session, task.project_id)

    if project is None:
        return None

    if project.owner_id != owner_id:
        return None

    return task

async def create_task(session: AsyncSession, owner_id: int, task_data: TaskCreate):
    project = await project_repository.get_project(session, task_data.project_id)

    if project is None:
        return None

    if project.owner_id != owner_id:
        return None

    task = Task(**task_data.model_dump())

    return await task_repository.create_task(session, task)

async def update_task(session: AsyncSession, task_id: int, owner_id: int, task_data: TaskUpdate):
    task = await get_task(session, task_id, owner_id)

    if task is None:
        return None, "task_not_found"

    update_data = task_data.model_dump(exclude_unset=True)

    if "project_id" in update_data:
        project = await project_repository.get_project(session, update_data["project_id"])

        if project is None:
            return None, "project_not_found"

        if project.owner_id != owner_id:
            return None, "project_not_found"

    task = await task_repository.update_task(session, task, update_data)

    return task, None

async def delete_task(session: AsyncSession, task_id: int, owner_id: int):
    task = await get_task(session, task_id, owner_id)

    if task is None:
        return False

    await task_repository.delete_task(session, task)

    return True