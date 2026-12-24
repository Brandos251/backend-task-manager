from fastapi import APIRouter, HTTPException, Depends, status

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.schemas.task import TaskResponse, TaskUpdate, TaskCreate
from app.db.session import get_session
from app.services import task as task_service
from app.models import User
from app.dependencies.auth import get_current_user


router = APIRouter(prefix='/db/tasks', tags=['tasks'])


@router.get("/", response_model=list[TaskResponse])
async def get_tasks(session: AsyncSession = Depends(get_session),current_user: User = Depends(get_current_user)):
    return await task_service.get_tasks(session, current_user.id)

@router.get('/{task_id}', response_model=TaskResponse)
async def get_task(task_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    task = await task_service.get_task(session, task_id, current_user.id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена"
        )

    return task

@router.post('/', status_code=status.HTTP_201_CREATED, response_model=TaskResponse)
async def create_task(task_data: TaskCreate, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        task = await task_service.create_task(session, current_user.id, task_data)

        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Проект не найден'
            )

        return task
    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )

@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, task_data: TaskUpdate, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        task, error = await task_service.update_task(session, task_id, current_user.id, task_data)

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
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )

@router.delete('/{task_id}')
async def delete_task(task_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        deleted = await task_service.delete_task(session, task_id, current_user.id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Задача не найдена'
            )

        return {'message': 'Task has been deleted'}

    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Не удалось удалить задачу из-за ограничения целостности данных'
        )