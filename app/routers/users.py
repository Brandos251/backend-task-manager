from fastapi import APIRouter, HTTPException, status, Depends

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.schemas.user import UserResponse, UserUpdate

from app.db.session import get_session
from app.services import user as user_service
from app.models import User
from app.dependencies.auth import get_current_user

router = APIRouter(prefix='/db/users', tags=['users'])

@router.get('/me', response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.patch('/me', response_model=UserResponse)
async def update_me(user_data: UserUpdate, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        user = await user_service.update_user(session, current_user.id, user_data)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Пользователь не найден'
            )

        return user

    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )
    
@router.delete('/me')
async def delete_me(session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        deleted = await user_service.delete_user(session, current_user.id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Пользователь не найден'
            )

        return {'message': 'The user has been deleted'}

    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )

    