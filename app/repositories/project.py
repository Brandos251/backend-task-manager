from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Project

async def get_projects(session: AsyncSession, owner_id: int, is_archived: bool | None = None):
    stmt = (
        select(Project)
        .where(Project.owner_id == owner_id)
        .order_by(Project.id)
    )

    if is_archived is not None:
        stmt = stmt.where(Project.is_archived == is_archived)

    result = await session.scalars(stmt)

    return result.all()

async def get_project(session: AsyncSession, project_id: int):
    return await session.get(Project, project_id)

async def get_project_with_tasks(session: AsyncSession,project_id: int):
    stmt = (
        select(Project)
        .options(selectinload(Project.tasks))
        .where(Project.id == project_id)
    )

    return await session.scalar(stmt)

async def create_project(session: AsyncSession, project: Project):
    session.add(project)

    await session.commit()
    await session.refresh(project)

    return project

async def update_project(session: AsyncSession, project: Project, update_data: dict):
    for field, value in update_data.items():
        setattr(project, field, value)

    await session.commit()
    await session.refresh(project)

    return project

async def delete_project(session: AsyncSession, project: Project):
    await session.delete(project)
    await session.commit()