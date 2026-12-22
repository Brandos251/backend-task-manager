from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Comment


async def get_comment(session: AsyncSession, comment_id: int):
    return await session.get(Comment, comment_id)

async def create_comment(session: AsyncSession, comment: Comment):
    session.add(comment)

    await session.commit()
    await session.refresh(comment)

    return comment

async def update_comment_task(session: AsyncSession, comment: Comment, update_data: dict):
    for field, value in update_data.items():
        setattr(comment, field, value)

    await session.commit()
    await session.refresh(comment)

    return comment

async def delete_comment(session: AsyncSession, comment: Comment):
    await session.delete(comment)
    await session.commit()