from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.apps.users.schemas import TokenResponse, UserCreate, UserRead
from app.apps.users.service import authenticate_user, register_user
from app.core.dependencies import CurrentUser, DBSession
from app.core.security import create_access_token

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(payload: UserCreate, db: DBSession) -> UserRead:
    return register_user(db, payload)


@router.post("/login", response_model=TokenResponse)
def login(
    db: DBSession,
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> TokenResponse:
    user = authenticate_user(db, form_data.username, form_data.password)
    return TokenResponse(access_token=create_access_token(str(user.id)))


@router.get("/me", response_model=UserRead)
def me(current_user: CurrentUser) -> UserRead:
    return current_user
