from fastapi import APIRouter, HTTPException, status, Depends

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas.project import ProjectResponse, ProjectCreate, ProjectUpdate
from app.schemas.task import TaskResponse

from app.db.session import get_session
from app.services import project as project_service

router = APIRouter(prefix='/db/projects', tags=['projects'])

@router.get('/', response_model=list[ProjectResponse])
def get_projects(is_archived: bool | None = None, session: Session = Depends(get_session)):
    return project_service.get_projects(session, is_archived)

@router.get('/{project_id}', response_model=ProjectResponse)
def get_project(project_id: int, session: Session = Depends(get_session)):
    project = project_service.get_project(session, project_id)

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Проект не найден'
        )

    return project

@router.get('/{project_id}/tasks', response_model=list[TaskResponse])
def get_project_tasks(project_id: int, session: Session = Depends(get_session)):
    tasks = project_service.get_project_tasks(session, project_id)

    if tasks is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Проект не найден'
        )

    return tasks
    

@router.post('/', status_code=status.HTTP_201_CREATED, response_model=ProjectResponse)
def create_project(project_data: ProjectCreate, session: Session = Depends(get_session)):

    try:
        project = project_service.create_project(session, project_data)

        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Пользователь не найден'
            )
        
        return project
       
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )

@router.patch('/{project_id}', response_model=ProjectResponse)
def update_project(project_id: int, project_data: ProjectUpdate, session: Session = Depends(get_session)):
    try:
        project, error = project_service.update_project(session, project_id, project_data)

        if error == "project_not_found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Проект не найден'
            )

        if error == "user_not_found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Пользователь не найден'
            )

        return project
    
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время операции в БД произошла ошибка'
        )

@router.delete('/{project_id}')
def delete_project( project_id: int, session: Session = Depends(get_session)):
    try:
        deleted = project_service.delete_project(session, project_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Проект не найден'
            )

        return {'message': 'Project has been deleted'}

    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время операции в БД произошла ошибка'
        )