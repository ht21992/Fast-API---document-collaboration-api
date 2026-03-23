from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.apps.activity.models import ActivityLog
from app.apps.documents import crud
from app.apps.documents.models import Document, DocumentMember
from app.apps.documents.schemas import (
    DocumentCreate,
    DocumentShareCreate,
    DocumentUpdate,
)
from app.apps.users.models import User
from app.common.enums import ActivityType, DocumentPermission
from app.core.websocket_manager import manager


def create_document_for_user(
    db: Session, payload: DocumentCreate, current_user: User
) -> Document:
    document = Document(
        title=payload.title,
        content=payload.content,
        visibility=payload.visibility,
        owner_id=current_user.id,
    )
    db.add(document)
    db.flush()

    owner_membership = DocumentMember(
        document_id=document.id,
        user_id=current_user.id,
        permission=DocumentPermission.OWNER,
        granted_by_id=current_user.id,
    )
    db.add(owner_membership)

    crud.create_version(
        db,
        document_id=document.id,
        author_id=current_user.id,
        version_number=1,
        content_snapshot=payload.content,
    )

    db.add(
        ActivityLog(
            activity_type=ActivityType.DOCUMENT_CREATED,
            message=f"Document '{payload.title}' created",
            actor_id=current_user.id,
            document_id=document.id,
        )
    )

    db.commit()
    db.refresh(document)
    return document


def user_document_permission(
    document: Document, user: User
) -> DocumentPermission | None:
    if document.owner_id == user.id:
        return DocumentPermission.OWNER

    for member in document.members:
        if member.user_id == user.id:
            return member.permission
    return None


def require_document_access(document: Document, user: User) -> DocumentPermission:
    permission = user_document_permission(document, user)
    if permission is None:
        raise HTTPException(status_code=403, detail="No access to this document")
    return permission


def require_edit_access(document: Document, user: User) -> DocumentPermission:
    permission = require_document_access(document, user)
    if permission not in {DocumentPermission.OWNER, DocumentPermission.EDITOR}:
        raise HTTPException(status_code=403, detail="Edit access required")
    return permission


def require_owner_access(document: Document, user: User) -> None:
    permission = require_document_access(document, user)
    if permission != DocumentPermission.OWNER:
        raise HTTPException(status_code=403, detail="Owner access required")


async def update_document(
    db: Session,
    *,
    document: Document,
    payload: DocumentUpdate,
    current_user: User,
) -> Document:
    require_edit_access(document, current_user)

    data = payload.model_dump(exclude_unset=True)
    old_content = document.content

    for field, value in data.items():
        setattr(document, field, value)

    if "content" in data and data["content"] != old_content:
        next_version = len(document.versions) + 1
        crud.create_version(
            db,
            document_id=document.id,
            author_id=current_user.id,
            version_number=next_version,
            content_snapshot=document.content,
        )

    db.add(
        ActivityLog(
            activity_type=ActivityType.DOCUMENT_UPDATED,
            message=f"Document '{document.title}' updated",
            actor_id=current_user.id,
            document_id=document.id,
        )
    )

    db.commit()
    db.refresh(document)

    await manager.broadcast(
        document.id,
        {
            "type": "document_updated",
            "document_id": document.id,
            "actor_id": current_user.id,
            "title": document.title,
            "content": document.content,
            "visibility": document.visibility.value,
        },
    )

    return document


def share_document(
    db: Session,
    *,
    document: Document,
    payload: DocumentShareCreate,
    current_user: User,
) -> DocumentMember:
    require_owner_access(document, current_user)

    existing = crud.get_membership(db, document.id, payload.user_id)
    if existing:
        existing.permission = payload.permission
        existing.granted_by_id = current_user.id
        db.add(
            ActivityLog(
                activity_type=ActivityType.DOCUMENT_SHARED,
                message=f"Document '{document.title}' shared with user {payload.user_id} as {payload.permission.value}",
                actor_id=current_user.id,
                document_id=document.id,
            )
        )
        db.commit()
        db.refresh(existing)
        return existing

    membership = DocumentMember(
        document_id=document.id,
        user_id=payload.user_id,
        permission=payload.permission,
        granted_by_id=current_user.id,
    )
    db.add(membership)
    db.add(
        ActivityLog(
            activity_type=ActivityType.DOCUMENT_SHARED,
            message=f"Document '{document.title}' shared with user {payload.user_id} as {payload.permission.value}",
            actor_id=current_user.id,
            document_id=document.id,
        )
    )
    db.commit()
    db.refresh(membership)
    return membership


def soft_delete_document(
    db: Session,
    *,
    document: Document,
    current_user: User,
) -> Document:
    require_owner_access(document, current_user)

    if document.is_deleted:
        raise HTTPException(status_code=400, detail="Document is already deleted")

    document.is_deleted = True
    db.add(
        ActivityLog(
            activity_type=ActivityType.DOCUMENT_SOFT_DELETED,
            message=f"Document '{document.title}' moved to trash",
            actor_id=current_user.id,
            document_id=document.id,
        )
    )
    db.commit()
    db.refresh(document)
    return document


def restore_document(
    db: Session,
    *,
    document: Document,
    current_user: User,
) -> Document:
    require_owner_access(document, current_user)

    if not document.is_deleted:
        raise HTTPException(status_code=400, detail="Document is not deleted")

    document.is_deleted = False
    db.add(
        ActivityLog(
            activity_type=ActivityType.DOCUMENT_RESTORED,
            message=f"Document '{document.title}' restored from trash",
            actor_id=current_user.id,
            document_id=document.id,
        )
    )
    db.commit()
    db.refresh(document)
    return document
