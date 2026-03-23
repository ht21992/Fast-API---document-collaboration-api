from __future__ import annotations

from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.apps.documents.models import Document, DocumentMember, DocumentVersion
from app.apps.users.models import User


def create_document(db: Session, document: Document) -> Document:
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


def get_document(db: Session, document_id: int) -> Document | None:
    return (
        db.query(Document)
        .options(
            joinedload(Document.members).joinedload(DocumentMember.user),
            joinedload(Document.versions),
        )
        .filter(Document.id == document_id, Document.is_deleted.is_(False))
        .first()
    )


def get_document_any_state(db: Session, document_id: int) -> Document | None:
    return (
        db.query(Document)
        .options(
            joinedload(Document.members).joinedload(DocumentMember.user),
            joinedload(Document.versions),
            joinedload(Document.activities),
        )
        .filter(Document.id == document_id)
        .first()
    )


def get_document_with_activity(db: Session, document_id: int) -> Document | None:
    return (
        db.query(Document)
        .options(
            joinedload(Document.members).joinedload(DocumentMember.user),
            joinedload(Document.versions),
            joinedload(Document.activities),
        )
        .filter(Document.id == document_id, Document.is_deleted.is_(False))
        .first()
    )


def list_visible_documents_for_user(db: Session, user: User) -> list[Document]:
    return (
        db.query(Document)
        .outerjoin(DocumentMember, DocumentMember.document_id == Document.id)
        .filter(
            Document.is_deleted.is_(False),
            or_(
                Document.owner_id == user.id,
                DocumentMember.user_id == user.id,
            ),
        )
        .options(
            joinedload(Document.members).joinedload(DocumentMember.user),
            joinedload(Document.versions),
        )
        .distinct()
        .order_by(Document.id.desc())
        .all()
    )


def get_membership(
    db: Session, document_id: int, user_id: int
) -> DocumentMember | None:
    return (
        db.query(DocumentMember)
        .filter(
            DocumentMember.document_id == document_id, DocumentMember.user_id == user_id
        )
        .first()
    )


def create_version(
    db: Session,
    *,
    document_id: int,
    author_id: int | None,
    version_number: int,
    content_snapshot: str,
) -> DocumentVersion:
    version = DocumentVersion(
        document_id=document_id,
        author_id=author_id,
        version_number=version_number,
        content_snapshot=content_snapshot,
    )
    db.add(version)
    db.flush()
    return version
