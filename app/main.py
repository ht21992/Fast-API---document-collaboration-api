from __future__ import annotations

# import app
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.apps.comments.router import router as comments_router
from app.apps.documents.router import router as documents_router
from app.apps.activity.router import router as activity_router

from app.apps.documents.websocket import router as documents_ws_router
from app.apps.users.router import router as users_router
from app.config import get_settings
from app.middleware import add_process_time, add_request_id

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.middleware("http")(add_request_id)
app.middleware("http")(add_process_time)

app.include_router(users_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
app.include_router(comments_router, prefix="/api/v1")
app.include_router(activity_router, prefix="/api/v1")
app.include_router(documents_ws_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Collaboration API running"}
