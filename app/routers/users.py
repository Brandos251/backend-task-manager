from fastapi import APIRouter, HTTPException, status, Depends

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas.user import UserResponse, UserCreate, UserUpdate
from app.schemas.project import ProjectResponse

from app.db.session import get_session
from app.services import user as user_service

router = APIRouter(prefix='/db/users', tags=['users'])

@router.get('/', response_model=list[UserResponse])
def get_users(session: Session = Depends(get_session)):
    return user_service.get_users(session)

@router.get('/{user_id}', response_model=UserResponse)
def get_user(user_id: int, session: Session = Depends(get_session)):
    user = user_service.get_user(session, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Пользователь не найден'
        )

    return user

@router.get('/{user_id}/projects', response_model=list[ProjectResponse])
def get_user_projects(user_id: int, session: Session = Depends(get_session)):
    projects = user_service.get_user_projects(session, user_id)

    if projects is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Пользователь не найден'
        )

    return projects

@router.post('/', status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def create_user(user_data: UserCreate, session: Session = Depends(get_session)):

    try:
        return user_service.create_user(session, user_data)
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )


@router.patch('/{user_id}', response_model=UserResponse)
def update_user(user_id: int, user_data: UserUpdate, session: Session = Depends(get_session)):
    try:
        user = user_service.update_user(session, user_id, user_data)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Пользователь не найден'
            )

        return user

    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )

@router.delete('/{user_id}')
def delete_user(user_id: int, session: Session = Depends(get_session)):
    try:
        deleted = user_service.delete_user(session, user_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Пользователь не найден'
            )

        return {'message': 'The user has been deleted'}

    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )

    