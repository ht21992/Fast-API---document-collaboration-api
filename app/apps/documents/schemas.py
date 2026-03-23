from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.common.enums import DocumentPermission, DocumentVisibility
from app.apps.users.schemas import UserRead


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(default="", max_length=50000)
    visibility: DocumentVisibility = DocumentVisibility.PRIVATE


class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, max_length=50000)
    visibility: DocumentVisibility | None = None


class DocumentShareCreate(BaseModel):
    user_id: int
    permission: DocumentPermission


class DocumentMemberRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    permission: DocumentPermission
    user: UserRead
    granted_by_id: int | None
    created_at: datetime


class DocumentVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    version_number: int
    content_snapshot: str
    author_id: int | None
    created_at: datetime


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    visibility: DocumentVisibility
    is_deleted: bool
    owner_id: int
    created_at: datetime
    updated_at: datetime


class DocumentDetailRead(DocumentRead):
    members: list[DocumentMemberRead]
    versions: list[DocumentVersionRead]
