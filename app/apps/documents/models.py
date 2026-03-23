from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.enums import DocumentPermission, DocumentVisibility
from app.common.mixins import TimestampMixin
from app.database import Base

if TYPE_CHECKING:
    from app.apps.users.models import User
    from app.apps.comments.models import Comment
    from app.apps.activity.models import ActivityLog


class Document(TimestampMixin, Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    visibility: Mapped[DocumentVisibility] = mapped_column(
        Enum(DocumentVisibility),
        default=DocumentVisibility.PRIVATE,
        nullable=False,
    )
    is_deleted: Mapped[bool] = mapped_column(default=False, nullable=False)

    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    owner: Mapped["User"] = relationship(
        back_populates="owned_documents",
        foreign_keys=[owner_id],
    )

    members: Mapped[list["DocumentMember"]] = relationship(
        "DocumentMember",
        back_populates="document",
        cascade="all, delete-orphan",
    )

    versions: Mapped[list["DocumentVersion"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
        order_by="DocumentVersion.version_number.desc()",
    )

    comments: Mapped[list["Comment"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
    )

    activities: Mapped[list["ActivityLog"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
    )


class DocumentMember(TimestampMixin, Base):
    __tablename__ = "document_members"
    __table_args__ = (
        UniqueConstraint(
            "document_id", "user_id", name="uq_document_members_document_id_user_id"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(String, nullable=False, default="viewer")

    permission: Mapped[DocumentPermission] = mapped_column(
        Enum(DocumentPermission),
        default=DocumentPermission.VIEWER,
        nullable=False,
    )
    granted_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    document: Mapped["Document"] = relationship(
        "Document",
        back_populates="members",
    )
    user: Mapped["User"] = relationship(
        "User",
        back_populates="memberships",
        foreign_keys=[user_id],
    )
    granted_by: Mapped["User | None"] = relationship(
        foreign_keys=[granted_by_id],
    )


class DocumentVersion(TimestampMixin, Base):
    __tablename__ = "document_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    version_number: Mapped[int] = mapped_column(nullable=False)
    content_snapshot: Mapped[str] = mapped_column(Text, nullable=False)

    document: Mapped["Document"] = relationship(back_populates="versions")
    author: Mapped["User"] = relationship(back_populates="versions")
