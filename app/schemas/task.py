from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    status: Literal['new', 'in_progress', 'done'] = 'new'
    priority: int = Field(default=0, ge=0)
    project_id: int = Field(gt=0)

class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None = None
    status: str
    priority: int
    project_id: int

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: Literal['new', 'in_progress', 'done'] | None = None
    priority: int | None = Field(default=None, ge=0)
    project_id: int | None = Field(default=None, gt=0)