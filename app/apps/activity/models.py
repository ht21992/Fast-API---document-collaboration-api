from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.common.enums import ActivityType
from app.common.mixins import TimestampMixin
from app.database import Base

if TYPE_CHECKING:
    from app.apps.users.models import User
    from app.apps.documents.models import Document


class ActivityLog(TimestampMixin, Base):
    __tablename__ = "activity_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    activity_type: Mapped[ActivityType] = mapped_column(
        Enum(ActivityType), nullable=False
    )
    message: Mapped[str] = mapped_column(String(255), nullable=False)

    actor_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    document_id: Mapped[int | None] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    actor: Mapped["User | None"] = relationship(back_populates="activities")
    document: Mapped["Document | None"] = relationship(back_populates="activities")
