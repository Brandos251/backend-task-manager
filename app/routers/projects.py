from fastapi import APIRouter, HTTPException, status, Depends

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.schemas.project import ProjectResponse, ProjectCreate, ProjectUpdate
from app.schemas.task import TaskResponse

from app.db.session import get_session
from app.services import project as project_service
from app.models import User
from app.dependencies.auth import get_current_user


router = APIRouter(prefix='/db/projects', tags=['projects'])


@router.get('/', response_model=list[ProjectResponse])
async def get_projects(is_archived: bool | None = None, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    return await project_service.get_projects(session, current_user.id, is_archived)

@router.get('/{project_id}', response_model=ProjectResponse)
async def get_project(project_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    project = await project_service.get_project(session, project_id, current_user.id)

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Проект не найден'
        )

    return project

@router.get('/{project_id}/tasks', response_model=list[TaskResponse])
async def get_project_tasks(project_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    tasks = await project_service.get_project_tasks(session, project_id, current_user.id)

    if tasks is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Проект не найден'
        )

    return tasks

@router.post('/', status_code=status.HTTP_201_CREATED, response_model=ProjectResponse)
async def create_project(project_data: ProjectCreate, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        project = await project_service.create_project(session, current_user.id, project_data)
    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время обработки операции в БД произошла ошибка'
        )

    return project

@router.patch('/{project_id}', response_model=ProjectResponse)
async def update_project(project_id: int, project_data: ProjectUpdate, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        project, error = await project_service.update_project(session, project_id, current_user.id, project_data)

        if error == 'project_not_found':
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Проект не найден'
            )

        return project
    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время операции в БД произошла ошибка'
        )

@router.delete('/{project_id}')
async def delete_project(project_id: int, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    try:
        deleted = await project_service.delete_project(session, project_id, current_user.id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Проект не найден'
            )

        return {'message': 'Project has been deleted'}

    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Во время операции в БД произошла ошибка'
        )