from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.enums import UserRole
from app.common.mixins import TimestampMixin
from app.database import Base

if TYPE_CHECKING:
    from app.apps.documents.models import DocumentMember, DocumentVersion, Document
    from app.apps.comments.models import Comment
    from app.apps.activity.models import ActivityLog


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    username: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )
    full_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole), default=UserRole.USER, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    owned_documents: Mapped[list["Document"]] = relationship(
        back_populates="owner",
        cascade="all, delete-orphan",
        foreign_keys="Document.owner_id",
    )

    memberships: Mapped[list["DocumentMember"]] = relationship(
        "DocumentMember",
        back_populates="user",
        foreign_keys="DocumentMember.user_id",
        cascade="all, delete-orphan",
    )

    versions: Mapped[list["DocumentVersion"]] = relationship(
        back_populates="author",
    )

    comments: Mapped[list["Comment"]] = relationship(
        back_populates="author",
    )

    activities: Mapped[list["ActivityLog"]] = relationship(
        back_populates="actor",
    )
