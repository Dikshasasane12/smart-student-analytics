"""Create tables and demo accounts: python -m database.seed"""
import os

import bcrypt
from sqlalchemy import select

from config import settings  # noqa: F401  (loads .env)
from database.connection import Base, SessionLocal, engine
from database.models import Role, User

ACCOUNTS = [
    ("admin", "Admin", "ADMIN_PASSWORD"),
    ("teacher", "Teacher", "TEACHER_PASSWORD"),
]


def seed() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        for username, role_name, env_key in ACCOUNTS:
            if session.scalar(select(User).where(User.username == username)):
                print(f"{username}: already exists")
                continue

            password = os.getenv(env_key, "")
            if len(password) < 8:
                print(f"{username}: set {env_key} (8+ characters) in .env")
                continue

            role = session.scalar(select(Role).where(Role.name == role_name))
            if role is None:
                role = Role(name=role_name)

            hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
            session.add(User(username=username, password_hash=hashed, role=role))
            session.commit()
            print(f"{username}: created")


if __name__ == "__main__":
    seed()