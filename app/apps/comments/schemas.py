from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.apps.users.schemas import UserRead


class CommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=5000)
    parent_id: int | None = None


class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    body: str
    document_id: int
    parent_id: int | None
    author: UserRead
    created_at: datetime
    updated_at: datetime
