from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Priority = Literal["low", "medium", "high"]
VALID_PRIORITIES: set[str] = {"low", "medium", "high"}


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    priority: Priority = "medium"

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Title cannot be blank")
        return stripped


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    priority: Priority | None = None
    completed: bool | None = None


class TaskRead(BaseModel):
    id: int
    title: str
    description: str | None
    priority: str
    completed: bool
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class TaskStats(BaseModel):
    total: int
    open: int
    completed: int
    high_priority_open: int
