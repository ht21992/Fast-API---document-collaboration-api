from __future__ import annotations

from sqlalchemy.orm import Session, joinedload

from app.apps.comments.models import Comment


def create_comment(db: Session, comment: Comment) -> Comment:
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def get_comment(db: Session, comment_id: int) -> Comment | None:
    return (
        db.query(Comment)
        .options(joinedload(Comment.author))
        .filter(Comment.id == comment_id)
        .first()
    )


def list_document_comments(db: Session, document_id: int) -> list[Comment]:
    return (
        db.query(Comment)
        .options(joinedload(Comment.author))
        .filter(Comment.document_id == document_id)
        .order_by(Comment.created_at.asc())
        .all()
    )
