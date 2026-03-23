from __future__ import annotations

import typer
from rich import print
from sqlalchemy.orm import Session

import app
from app.apps.users.models import User
from app.common.enums import UserRole
from app.core.security import hash_password
from app.database import SessionLocal

cli = typer.Typer(no_args_is_help=True)


@cli.callback()
def main() -> None:
    pass


def get_db() -> Session:
    return SessionLocal()


@cli.command("createsuperuser")
def create_superuser(
    email: str = typer.Option(..., "--email", prompt=True),
    username: str = typer.Option(..., "--username", prompt=True),
    password: str = typer.Option(
        ..., "--password", prompt=True, hide_input=True, confirmation_prompt=True
    ),
    full_name: str = typer.Option("", "--full-name"),
) -> None:
    db = get_db()
    try:
        email = email.strip().lower()
        username = username.strip().lower()
        full_name = full_name.strip() or None

        if db.query(User).filter(User.email == email).first():
            print(f"[red]Email already exists: {email}[/red]")
            raise typer.Exit(code=1)

        if db.query(User).filter(User.username == username).first():
            print(f"[red]Username already exists: {username}[/red]")
            raise typer.Exit(code=1)

        user = User(
            email=email,
            username=username,
            full_name=full_name,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        print("[green]Superuser created successfully.[/green]")
        print(f"ID: {user.id}")
        print(f"Email: {user.email}")
        print(f"Username: {user.username}")
    finally:
        db.close()


if __name__ == "__main__":
    cli()
