from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import user as user_repository
from app.schemas.user import UserCreate, UserUpdate
from app.models import User


async def get_users(session: AsyncSession):
    return await user_repository.get_users(session)

async def get_user(session: AsyncSession, user_id: int):
    return await user_repository.get_user(session, user_id)

async def create_user(session: AsyncSession, user_data: UserCreate):
    user = User(**user_data.model_dump())

    return await user_repository.create_user(session, user)

async def update_user(session: AsyncSession, user_id: int, user_data: UserUpdate):
    user = await user_repository.get_user(session, user_id)

    if user is None:
        return None

    update_data = user_data.model_dump(exclude_unset=True)

    return await user_repository.update_user(session, user, update_data)

async def delete_user(session: AsyncSession, user_id: int):
    user = await user_repository.get_user(session, user_id)

    if user is None:
        return False

    await user_repository.delete_user(session, user)

    return True

async def get_user_projects(session: AsyncSession, user_id: int):
    user = await user_repository.get_user_with_projects(session, user_id)

    if user is None:
        return None

    return user.projects
