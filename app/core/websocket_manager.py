from __future__ import annotations

from collections import defaultdict

from fastapi import WebSocket


class DocumentConnectionManager:
    def __init__(self) -> None:
        self.active_connections: dict[int, list[WebSocket]] = defaultdict(list)
        self.connection_users: dict[WebSocket, int] = {}

    async def connect(
        self, document_id: int, websocket: WebSocket, user_id: int
    ) -> None:
        self.active_connections[document_id].append(websocket)
        self.connection_users[websocket] = user_id

    def disconnect(self, document_id: int, websocket: WebSocket) -> None:
        if websocket in self.active_connections[document_id]:
            self.active_connections[document_id].remove(websocket)
        self.connection_users.pop(websocket, None)

    async def broadcast(self, document_id: int, message: dict) -> None:
        stale: list[WebSocket] = []

        for websocket in list(self.active_connections[document_id]):
            try:
                await websocket.send_json(message)
            except Exception:
                stale.append(websocket)

        for websocket in stale:
            self.disconnect(document_id, websocket)


manager = DocumentConnectionManager()
