from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Project

def get_projects(session: Session, is_archived: bool | None = None):
    stmt = select(Project).order_by(Project.id)
    
    if is_archived is not None:
        stmt = stmt.where(Project.is_archived == is_archived)
    
    projects = session.scalars(stmt).all()
    
    return projects

def get_project(session: Session, project_id: int):
    return session.get(Project, project_id)

def create_project(session: Session, project: Project):
    session.add(project)
    session.commit()
    session.refresh(project)

    return project

def update_project(session: Session, project: Project, update_data: dict):
    for field, value in update_data.items():
        setattr(project, field, value)

    session.commit()
    session.refresh(project)

    return project

def delete_project(session: Session, project: Project):
    session.delete(project)
    session.commit()