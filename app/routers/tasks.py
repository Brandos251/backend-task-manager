from fastapi import APIRouter, HTTPException, Depends, status

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas.task import TaskResponse, TaskUpdate, TaskCreate
from app.db.session import get_session
from app.services import task as task_service
from app.models import User
from app.dependencies.auth import get_current_user

router = APIRouter(prefix='/db/tasks', tags=['tasks'])

@router.get("/", response_model=list[TaskResponse])
def get_tasks(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    return task_service.get_tasks(session,current_user.id)

@router.get('/{task_id}', response_model=TaskResponse)
def get_task(task_id: int, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    task = task_service.get_task(session, task_id, current_user.id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена"
        )

    return task

@router.post('/', status_code=status.HTTP_201_CREATED, response_model=TaskResponse)
def create_task(task_data: TaskCreate, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        task = task_service.create_task(session, current_user.id, task_data)

        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Проект не найден'
            )

        return task

    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )

@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_data: TaskUpdate, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        task, error = task_service.update_task(session, task_id, current_user.id, task_data)

        if error == "task_not_found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Задача не найдена"
            )

        if error == "project_not_found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Проект не найден"
            )

        return task

    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )
    
@router.delete('/{task_id}')
def delete_task(task_id: int, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    deleted = task_service.delete_task(session, task_id, current_user.id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Задача не найдена'
        )

    return {"message": "Task has been deleted"}
