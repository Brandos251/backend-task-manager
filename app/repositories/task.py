from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Task, Project


async def get_tasks(session: AsyncSession, owner_id: int):
    stmt = (
        select(Task)
        .join(Project)
        .where(Project.owner_id == owner_id)
        .order_by(Task.id)
    )

    result = await session.scalars(stmt)

    return result.all()

async def get_task(session: AsyncSession, task_id: int):
    return await session.get(Task, task_id)

async def get_task_with_comments(session: AsyncSession, task_id: int):
    stmt = (
        select(Task)
        .options(selectinload(Task.comments))
        .where(Task.id == task_id)
    )

    return await session.scalar(stmt)

async def create_task(session: AsyncSession, task: Task):
    session.add(task)

    await session.commit()
    await session.refresh(task)

    return task

async def update_task(session: AsyncSession, task: Task, update_data: dict):
    for field, value in update_data.items():
        setattr(task, field, value)

    await session.commit()
    await session.refresh(task)

    return task

async def delete_task(session: AsyncSession, task: Task):
    await session.delete(task)
    await session.commit()