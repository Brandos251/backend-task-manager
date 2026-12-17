from pydantic import BaseModel, ConfigDict, Field

class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    owner_id: int = Field(gt=0)
    is_archived: bool = False

class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    owner_id: int
    is_archived: bool

class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    owner_id: int | None = Field(default=None, gt=0)
    is_archived: bool | None = None

    