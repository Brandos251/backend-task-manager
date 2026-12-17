from sqlalchemy.orm import Session

from app.repositories import user as user_repository
from app.schemas.user import UserCreate, UserUpdate
from app.models import User


def get_users(session: Session):
    return user_repository.get_users(session)

def get_user(session: Session, user_id: int):
    return user_repository.get_user(session, user_id)

def create_user(session: Session, user_data: UserCreate):
    user = User(**user_data.model_dump())

    return user_repository.create_user(session, user)

def update_user(session: Session, user_id: int, user_data: UserUpdate):
    user = user_repository.get_user(session, user_id)

    if user is None:
        return None

    update_data = user_data.model_dump(exclude_unset=True)

    return user_repository.update_user(session, user, update_data)

def delete_user(session: Session, user_id: int):
    user = user_repository.get_user(session, user_id)

    if user is None:
        return False

    user_repository.delete_user(session, user)

    return True

def get_user_projects(session: Session, user_id: int):
    user = user_repository.get_user(session, user_id)

    if user is None:
        return None

    return user.projects
