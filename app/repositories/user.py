from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models import User

def get_users(session: Session):
    stmt = select(User).order_by(User.id)

    return session.scalars(stmt).all()
   
def get_user(session: Session, user_id: int):
    return session.get(User, user_id)
 
def create_user(session: Session, user: User):
    session.add(user)
    session.commit()
    session.refresh(user)

    return user

def update_user(session: Session, user: User, update_data: dict):
    for field, value in update_data.items():
        setattr(user, field, value)

    session.commit()
    session.refresh(user)

    return user

def delete_user(session: Session, user: User):
    session.delete(user)
    session.commit()

def get_user_by_email(session: Session, email: str):
    stmt = select(User).where(User.email == email)

    return session.scalar(stmt)

