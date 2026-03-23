from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.apps.documents import crud as document_crud
from app.apps.documents.service import require_document_access
from app.apps.activity.models import ActivityLog
from app.apps.activity.schemas import ActivityLogRead
from app.core.dependencies import CurrentUser, DBSession

router = APIRouter(prefix="/documents/{document_id}/activity", tags=["activity"])


@router.get("/", response_model=list[ActivityLogRead])
def list_document_activity(
    document_id: int,
    db: DBSession,
    current_user: CurrentUser,
) -> list[ActivityLogRead]:
    document = document_crud.get_document_with_activity(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    require_document_access(document, current_user)
    return document.activities
