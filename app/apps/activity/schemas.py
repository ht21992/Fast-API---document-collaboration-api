from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.common.enums import ActivityType


class ActivityLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    activity_type: ActivityType
    message: str
    actor_id: int | None
    document_id: int | None
    created_at: datetime
