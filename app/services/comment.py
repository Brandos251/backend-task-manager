from sqlalchemy.orm import Session

from app.repositories import task as task_repository
from app.repositories import comment as comment_repository
from app.models import Comment
from app.schemas.comment import CommentCreate, CommentUpdate


def get_task_comments(session: Session, task_id: int):
    task = task_repository.get_task(session, task_id)

    if task is None:
        return None

    return task.comments


def get_comment(session: Session, task_id: int, comment_id: int):
    task = task_repository.get_task(session, task_id)

    if task is None:
        return None, "task_not_found"

    comment = comment_repository.get_comment(session, comment_id)

    if comment is None:
        return None, "comment_not_found"

    if comment.task_id != task_id:
        return None, "comment_not_found"

    return comment, None

def create_comment(session: Session, task_id: int, comment_data: CommentCreate):
    task = task_repository.get_task(session, task_id)

    if task is None:
        return None

    comment = Comment(**comment_data.model_dump(), task_id=task_id)

    return comment_repository.create_comment(session, comment)

def update_comment_task(session: Session, task_id: int, comment_id: int, comment_data: CommentUpdate):
    task = task_repository.get_task(session, task_id)

    if task is None:
        return None, "task_not_found"

    comment = comment_repository.get_comment(session, comment_id)

    if comment is None:
        return None, "comment_not_found"

    if comment.task_id != task_id:
        return None, "comment_not_found"

    update_data = comment_data.model_dump(exclude_unset=True)

    comment = comment_repository.update_comment_task(session, comment, update_data)

    return comment, None

def delete_comment_task(session: Session, task_id: int, comment_id: int):
    task = task_repository.get_task(session, task_id)

    if task is None:
        return False, "task_not_found"

    comment = comment_repository.get_comment(session, comment_id)

    if comment is None:
        return False, "comment_not_found"

    if comment.task_id != task_id:
        return False, "comment_not_found"

    comment_repository.delete_comment(session, comment)

    return True, None