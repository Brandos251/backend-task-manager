from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

class CommentCreate(BaseModel):
    comment: str = Field(min_length=1)

class CommentUpdate(BaseModel):
    comment: str | None = Field(default=None, min_length=1)

class CommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    comment: str
    created_at: datetime
    task_id: int

    