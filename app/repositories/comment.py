from sqlalchemy.orm import Session

from app.models import Comment


def get_comment(session: Session, comment_id: int):
    return session.get(Comment, comment_id)

def create_comment(session: Session, comment: Comment):
    session.add(comment)
    session.commit()
    session.refresh(comment)

    return comment

def update_comment_task(session: Session, comment: Comment, update_data: dict):
    for field, value in update_data.items():
        setattr(comment, field, value)

    session.commit()
    session.refresh(comment)

    return comment

def delete_comment(session: Session, comment: Comment):
    session.delete(comment)
    session.commit()
