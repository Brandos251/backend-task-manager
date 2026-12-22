from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select

from app.models import User

async def get_users(session: AsyncSession):
    stmt = select(User).order_by(User.id)

    result = await session.scalars(stmt)

    return result.all()
   
async def get_user(session: AsyncSession, user_id: int):
    return await session.get(User, user_id)
 
async def create_user(session: AsyncSession, user: User):
    session.add(user)

    await session.commit()
    await session.refresh(user)

    return user

async def update_user(session: AsyncSession, user: User, update_data: dict):
    for field, value in update_data.items():
        setattr(user, field, value)

    await session.commit()
    await session.refresh(user)

    return user

async def delete_user(session: AsyncSession, user: User):
    await session.delete(user)
    await session.commit()

async def get_user_by_email(session: AsyncSession, email: str):
    stmt = select(User).where(User.email == email)

    return await session.scalar(stmt)

async def get_user_with_projects(session: AsyncSession, user_id: int):
    stmt = (
        select(User)
        .options(selectinload(User.projects))
        .where(User.id == user_id)
    )

    return await session.scalar(stmt)

