from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.apps.activity.models import ActivityLog
from app.apps.comments.models import Comment
from app.apps.comments.schemas import CommentCreate
from app.apps.documents.models import Document
from app.apps.documents.service import require_document_access
from app.apps.users.models import User
from app.common.enums import ActivityType


def create_comment_for_document(
    db: Session,
    *,
    document: Document,
    payload: CommentCreate,
    current_user: User,
) -> Comment:
    require_document_access(document, current_user)

    if payload.parent_id is not None:
        parent = (
            db.query(Comment)
            .filter(Comment.id == payload.parent_id, Comment.document_id == document.id)
            .first()
        )
        if not parent:
            raise HTTPException(
                status_code=400, detail="Parent comment not found in this document"
            )

    comment = Comment(
        body=payload.body,
        document_id=document.id,
        author_id=current_user.id,
        parent_id=payload.parent_id,
    )
    db.add(comment)
    db.add(
        ActivityLog(
            activity_type=ActivityType.COMMENT_ADDED,
            message=f"Comment added to document '{document.title}'",
            actor_id=current_user.id,
            document_id=document.id,
        )
    )
    db.commit()
    db.refresh(comment)
    return comment
