from __future__ import annotations

import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import JWTError
from sqlalchemy.orm import Session

from app.apps.documents import crud as document_crud
from app.apps.documents.service import require_document_access
from app.apps.users.models import User
from app.core.security import decode_access_token
from app.core.websocket_manager import manager
from app.database import SessionLocal

router = APIRouter(tags=["document-live"])


def get_user_from_token(db: Session, token: str) -> User | None:
    try:
        payload = decode_access_token(token)
        subject = payload.get("sub")
        if not subject:
            return None

        return (
            db.query(User)
            .filter(User.id == int(subject), User.is_active.is_(True))
            .first()
        )
    except (JWTError, ValueError):
        return None


@router.websocket("/ws/documents/{document_id}")
async def document_live(websocket: WebSocket, document_id: int) -> None:
    db = SessionLocal()

    authenticated = False
    user: User | None = None

    try:
        await websocket.accept()

        # Client must authenticate immediately after connection.
        try:
            auth_message = await asyncio.wait_for(websocket.receive_json(), timeout=10)
        except asyncio.TimeoutError:
            await websocket.close(code=1008, reason="Authentication timeout")
            return

        if auth_message.get("type") != "auth":
            await websocket.close(code=1008, reason="First message must be auth")
            return

        token = auth_message.get("token")
        if not isinstance(token, str) or not token.strip():
            await websocket.close(code=1008, reason="Missing token")
            return

        user = get_user_from_token(db, token)
        if not user:
            await websocket.close(code=1008, reason="Invalid token")
            return

        document = document_crud.get_document(db, document_id)
        if not document:
            await websocket.close(code=1008, reason="Document not found")
            return

        try:
            require_document_access(document, user)
        except Exception:
            await websocket.close(code=1008, reason="Access denied")
            return

        authenticated = True
        await manager.connect(document_id, websocket, user.id)

        await websocket.send_json(
            {
                "type": "auth_ok",
                "document_id": document_id,
                "user_id": user.id,
                "username": user.username,
            }
        )

        await manager.broadcast(
            document_id,
            {
                "type": "presence_join",
                "document_id": document_id,
                "user_id": user.id,
                "username": user.username,
            },
        )

        while True:
            payload = await websocket.receive_json()

            if payload.get("type") == "auth":
                await websocket.send_json(
                    {
                        "type": "error",
                        "detail": "Already authenticated",
                    }
                )
                continue

            await manager.broadcast(
                document_id,
                {
                    "type": "document_event",
                    "document_id": document_id,
                    "user_id": user.id,
                    "payload": payload,
                },
            )

    except WebSocketDisconnect:
        pass
    finally:
        if authenticated:
            manager.disconnect(document_id, websocket)
        db.close()
