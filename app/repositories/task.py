from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Task, Project

def get_tasks(session: Session, owner_id: int):
    stmt = (
        select(Task)
        .join(Project)
        .where(Project.owner_id == owner_id)
        .order_by(Task.id)
    )

    return session.scalars(stmt).all()

def get_task(session: Session, task_id: int):
    return session.get(Task, task_id)

def create_task(session: Session, task: Task):
    session.add(task)
    session.commit()
    session.refresh(task)

    return task

def update_task(session: Session, task: Task, update_data: dict):
    for field, value in update_data.items():
        setattr(task, field, value)

    session.commit()
    session.refresh(task)

    return task

def delete_task(session: Session, task: Task):
    session.delete(task)
    session.commit()

