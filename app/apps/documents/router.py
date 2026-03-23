from __future__ import annotations

from fastapi import APIRouter, HTTPException, Response, status

from app.apps.documents import crud
from app.apps.documents.schemas import (
    DocumentCreate,
    DocumentDetailRead,
    DocumentMemberRead,
    DocumentRead,
    DocumentShareCreate,
    DocumentUpdate,
)
from app.apps.documents.service import (
    create_document_for_user,
    share_document,
    soft_delete_document,
    restore_document,
    update_document,
)
from app.core.dependencies import CurrentUser, DBSession

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/", response_model=DocumentRead, status_code=201)
def create_document(
    payload: DocumentCreate,
    db: DBSession,
    current_user: CurrentUser,
) -> DocumentRead:
    return create_document_for_user(db, payload, current_user)


@router.get("/", response_model=list[DocumentRead])
def list_documents(db: DBSession, current_user: CurrentUser) -> list[DocumentRead]:
    return crud.list_visible_documents_for_user(db, current_user)


@router.get("/{document_id}", response_model=DocumentDetailRead)
def get_document(
    document_id: int, db: DBSession, current_user: CurrentUser
) -> DocumentDetailRead:
    document = crud.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    from app.apps.documents.service import require_document_access

    require_document_access(document, current_user)
    return document


@router.patch("/{document_id}", response_model=DocumentDetailRead)
async def patch_document(
    document_id: int,
    payload: DocumentUpdate,
    db: DBSession,
    current_user: CurrentUser,
) -> DocumentDetailRead:
    document = crud.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return await update_document(
        db, document=document, payload=payload, current_user=current_user
    )


@router.post("/{document_id}/share", response_model=DocumentMemberRead)
def share(
    document_id: int,
    payload: DocumentShareCreate,
    db: DBSession,
    current_user: CurrentUser,
) -> DocumentMemberRead:
    document = crud.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return share_document(
        db, document=document, payload=payload, current_user=current_user
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: DBSession,
    current_user: CurrentUser,
) -> Response:
    document = crud.get_document_any_state(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    soft_delete_document(db, document=document, current_user=current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{document_id}/restore", response_model=DocumentDetailRead)
def restore_deleted_document(
    document_id: int,
    db: DBSession,
    current_user: CurrentUser,
) -> DocumentDetailRead:
    document = crud.get_document_any_state(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return restore_document(db, document=document, current_user=current_user)
