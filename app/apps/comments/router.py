from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.apps.comments import crud as comment_crud
from app.apps.comments.schemas import CommentCreate, CommentRead
from app.apps.comments.service import create_comment_for_document
from app.apps.documents import crud as document_crud
from app.core.dependencies import CurrentUser, DBSession

router = APIRouter(prefix="/documents/{document_id}/comments", tags=["comments"])


@router.get("/", response_model=list[CommentRead])
def list_comments(
    document_id: int, db: DBSession, current_user: CurrentUser
) -> list[CommentRead]:
    document = document_crud.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    from app.apps.documents.service import require_document_access

    require_document_access(document, current_user)
    return comment_crud.list_document_comments(db, document_id)


@router.post("/", response_model=CommentRead, status_code=201)
def create_comment(
    document_id: int,
    payload: CommentCreate,
    db: DBSession,
    current_user: CurrentUser,
) -> CommentRead:
    document = document_crud.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return create_comment_for_document(
        db, document=document, payload=payload, current_user=current_user
    )
