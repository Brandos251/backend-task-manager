from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.schemas.user import UserResponse
from app.schemas.auth import RegisterRequest, TokenResponse
from app.db.session import get_session
from app.services import auth as auth_service
from app.dependencies.rate_limit import check_login_rate_limit, record_failed_login, reset_login_rate_limit


router = APIRouter(prefix='/auth', tags=['auth'])

@router.post('/register', status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def register(register_data: RegisterRequest, session: Session = Depends(get_session)):
    try:
        user = auth_service.register_user(session, register_data)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail='Пользователь с таким email уже существует'
            )

        return user
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время регистрации произошла ошибка в БД'
        )

@router.post("/login", response_model=TokenResponse, dependencies=[Depends(check_login_rate_limit)])
def login(request: Request,form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    access_token = auth_service.authenticate_user(session, form_data.username, form_data.password)

    if access_token is None:
        record_failed_login(request)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Неверный пароль или email'
        )

    reset_login_rate_limit(request)

    return {
        'access_token': access_token,
        'token_type': 'bearer'
    }

