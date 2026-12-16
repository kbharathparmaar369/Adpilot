from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models import User, Workspace
from app.schemas.auth import LoginRequest, RegisterRequest


class EmailAlreadyRegistered(Exception):
    pass


def register_user(db: Session, data: RegisterRequest) -> User:
    """Create a user together with their own workspace."""
    email = data.email.lower()

    if db.scalar(select(User).where(User.email == email)):
        raise EmailAlreadyRegistered()

    user = User(
        name=data.name.strip(),
        email=email,
        password_hash=hash_password(data.password),
    )
    user.workspace = Workspace(name=f"{user.name}'s Workspace")
    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        # Two requests with the same email at once: the unique constraint caught it.
        db.rollback()
        raise EmailAlreadyRegistered()

    db.refresh(user)
    return user


def authenticate_user(db: Session, data: LoginRequest) -> User | None:
    """Return the user if the email and password are correct, otherwise None."""
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if user is None or not verify_password(data.password, user.password_hash):
        return None
    return user
