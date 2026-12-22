from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.auth import RegisterRequest
from app.repositories import user as user_repository
from app.core.security import hash_password, verify_password, create_access_token
from app.models import User

async def register_user(session: AsyncSession, register_data: RegisterRequest):
    existing_user = await user_repository.get_user_by_email(session, register_data.email)

    if existing_user is not None:
        return None

    hashed_password = hash_password(register_data.password)

    user = User(
        name = register_data.name,
        email = register_data.email,
        phone = register_data.phone,
        password_hash = hashed_password
    )

    return await user_repository.create_user(session, user)

async def authenticate_user(session: AsyncSession, email: str, password: str):
    user = await user_repository.get_user_by_email(session, email)

    if user is None:
        return None

    if user.password_hash is None:
        return None

    if not verify_password(password, user.password_hash):
        return None

    access_token = create_access_token({'sub': str(user.id)})

    return access_token

