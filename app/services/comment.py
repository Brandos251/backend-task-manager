from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import comment as comment_repository
from app.models import Comment
from app.schemas.comment import CommentCreate, CommentUpdate
from app.services import task as task_service
from app.repositories import task as task_repository


async def get_task_comments(session: AsyncSession, task_id: int, owner_id: int):
    task = await task_service.get_task(session, task_id, owner_id)

    if task is None:
        return None

    task_with_comments = await task_repository.get_task_with_comments(session, task_id)

    return task_with_comments.comments

async def get_comment(session: AsyncSession, task_id: int, comment_id: int, owner_id: int):
    task = await task_service.get_task(session, task_id, owner_id)

    if task is None:
        return None, "task_not_found"

    comment = await comment_repository.get_comment(session, comment_id)

    if comment is None:
        return None, "comment_not_found"

    if comment.task_id != task_id:
        return None, "comment_not_found"

    return comment, None

async def create_comment(session: AsyncSession, task_id: int, owner_id: int, comment_data: CommentCreate):
    task = await task_service.get_task(session, task_id, owner_id)

    if task is None:
        return None

    comment = Comment(**comment_data.model_dump(), task_id=task_id)

    return await comment_repository.create_comment(session, comment)

async def update_comment_task(session: AsyncSession, task_id: int, comment_id: int, owner_id: int, comment_data: CommentUpdate):
    comment, error = await get_comment(session, task_id, comment_id, owner_id)

    if error is not None:
        return None, error

    update_data = comment_data.model_dump(exclude_unset=True)

    comment = await comment_repository.update_comment_task(session, comment, update_data)

    return comment, None

async def delete_comment_task(session: AsyncSession, task_id: int, comment_id: int, owner_id: int):
    comment, error = await get_comment(session, task_id, comment_id, owner_id)
    if error is not None:
        return False, error

    await comment_repository.delete_comment(session, comment)

    return True, None