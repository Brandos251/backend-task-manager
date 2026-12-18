from sqlalchemy.orm import Session

from app.schemas.auth import RegisterRequest
from app.repositories import user as user_repository
from app.core.security import hash_password, verify_password, create_access_token
from app.models import User

def register_user(session: Session, register_data: RegisterRequest):
    existing_user = user_repository.get_user_by_email(session, register_data.email)

    if existing_user is not None:
        return None

    hashed_password = hash_password(register_data.password)

    user = User(
        name = register_data.name,
        email = register_data.email,
        phone = register_data.phone,
        password_hash = hashed_password
    )

    return user_repository.create_user(session, user)

def authenticate_user(session: Session, email: str, password: str):
    user = user_repository.get_user_by_email(session, email)

    if user is None:
        return None

    if user.password_hash is None:
        return None

    if not verify_password(password, user.password_hash):
        return None

    access_token = create_access_token({'sub': str(user.id)})

    return access_token

