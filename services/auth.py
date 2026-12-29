"""Login checks."""
import bcrypt
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import User


def authenticate(username: str, password: str) -> dict | None:
    """Return the user's details if the login is correct, otherwise None."""
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.username == username))
        if user is None or not user.is_active:
            return None
        try:
            if not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
                return None
        except ValueError:  # bcrypt rejects very long passwords
            return None
        return {"username": user.username, "role": user.role.name}