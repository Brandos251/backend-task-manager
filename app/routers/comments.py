from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.schemas.comment import CommentResponse, CommentCreate, CommentUpdate
from app.db.session import get_session
from app.services import comment as comment_service
from app.models import User
from app.dependencies.auth import get_current_user


router = APIRouter(prefix='/db/tasks', tags=['comments'])


@router.get('/{task_id}/comments', response_model=list[CommentResponse])
async def get_task_comments(task_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    comments = await comment_service.get_task_comments(session, task_id, current_user.id)

    if comments is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Задача не найдена'
        )

    return comments

@router.get('/{task_id}/comments/{comment_id}', response_model=CommentResponse)
async def get_comment_task(task_id: int, comment_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    comment, error = await comment_service.get_comment(session, task_id, comment_id, current_user.id)

    if error == 'task_not_found':
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Задача не найдена'
        )

    if error == 'comment_not_found':
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Комментарий для этой задачи не найден'
        )

    return comment

@router.post('/{task_id}/comments', status_code=status.HTTP_201_CREATED, response_model=CommentResponse)
async def create_comment_task(task_id: int, comment_data: CommentCreate, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        comment = await comment_service.create_comment(session, task_id, current_user.id, comment_data)

        if comment is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Задача не найдена'
            )

        return comment
    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )

@router.patch('/{task_id}/comments/{comment_id}', response_model=CommentResponse)
async def update_comment_task(task_id: int, comment_id: int, comment_data: CommentUpdate, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        comment, error = await comment_service.update_comment_task(session, task_id, comment_id, current_user.id, comment_data)

        if error == 'task_not_found':
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Задача не найдена'
            )

        if error == 'comment_not_found':
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Комментарий для этой задачи не найден'
            )

        return comment
    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )

@router.delete('/{task_id}/comments/{comment_id}')
async def delete_comment_task(task_id: int, comment_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    _, error = await comment_service.delete_comment_task(session, task_id, comment_id, current_user.id)

    if error == 'task_not_found':
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Задача не найдена'
        )

    if error == 'comment_not_found':
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Комментарий для этой задачи не найден'
        )

    return {'message': 'Comment has been deleted'}