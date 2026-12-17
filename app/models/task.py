from datetime import datetime

from sqlalchemy import Index, Identity, String, Text, Integer, DateTime, ForeignKey, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

class Task(Base):
    __tablename__ = "tasks"

    __table_args__ = (
        Index('idx_tasks_project_id', 'project_id'),
    )

    id: Mapped[int] = mapped_column(
        Identity(always=True),
        primary_key=True,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default=text("'new'"),
    )

    priority: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text('0'),        
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id"),
        nullable=False,
    )

    project: Mapped["Project"] = relationship(
        back_populates="tasks",
    )

    comments: Mapped[list['Comment']] = relationship(
        back_populates='task'
    )

    