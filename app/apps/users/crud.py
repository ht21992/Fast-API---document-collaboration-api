from __future__ import annotations

from sqlalchemy.orm import Session

from app.apps.users.models import User


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email.lower()).first()


def get_user_by_username(db: Session, username: str) -> User | None:
    return db.query(User).filter(User.username == username.lower()).first()


def create_user(
    db: Session,
    *,
    email: str,
    username: str,
    full_name: str | None,
    hashed_password: str,
) -> User:
    user = User(
        email=email.lower(),
        username=username.lower(),
        full_name=full_name,
        hashed_password=hashed_password,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
