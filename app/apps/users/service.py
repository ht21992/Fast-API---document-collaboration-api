from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.apps.users import crud
from app.apps.users.models import User
from app.apps.users.schemas import UserCreate
from app.core.security import hash_password, verify_password


def register_user(db: Session, payload: UserCreate) -> User:
    if crud.get_user_by_email(db, payload.email):
        raise HTTPException(status_code=400, detail="Email already exists")
    if crud.get_user_by_username(db, payload.username):
        raise HTTPException(status_code=400, detail="Username already exists")

    return crud.create_user(
        db,
        email=payload.email,
        username=payload.username,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )


def authenticate_user(db: Session, username_or_email: str, password: str) -> User:
    user = crud.get_user_by_email(db, username_or_email)
    if not user:
        user = crud.get_user_by_username(db, username_or_email)

    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Inactive user")
    return user
