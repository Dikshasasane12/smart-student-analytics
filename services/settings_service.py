"""Admin settings and user management."""
import bcrypt
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import Setting, User
from services import attendance_service, risk_service
from utils import grading

DEFAULTS = {"O": 90, "A+": 80, "A": 70, "B+": 60, "B": 50, "attendance": 75}


def load() -> dict[str, int]:
    with SessionLocal() as session:
        saved = {s.key: s.value for s in session.scalars(select(Setting))}
    return {**DEFAULTS, **saved}


def apply(values: dict[str, int]) -> None:
    """Make the rest of the app use these limits."""
    grading.GRADES[:] = [(values[g], g) for g in ["O", "A+", "A", "B+", "B"]] + [(0, "C")]
    attendance_service.LOW_ATTENDANCE = values["attendance"]
    risk_service.RULES["low_attendance"] = values["attendance"]


def save(values: dict[str, int]) -> str | None:
    limits = [values[g] for g in ["O", "A+", "A", "B+", "B"]]
    if not all(100 >= high > low >= 0 for high, low in zip(limits, limits[1:])):
        return "Grade limits must go down from O to B, between 0 and 100."
    if not 0 <= values["attendance"] <= 100:
        return "Attendance limit must be between 0 and 100."
    with SessionLocal() as session:
        for key in DEFAULTS:
            session.merge(Setting(key=key, value=int(values[key])))
        session.commit()
    apply(values)
    return None


def users() -> dict[str, bool]:
    """Username -> is active."""
    with SessionLocal() as session:
        return {u.username: u.is_active
                for u in session.scalars(select(User).order_by(User.username))}


def is_active(username: str) -> bool:
    return users().get(username, False)


def set_active(username: str, active: bool, current_user: str) -> str | None:
    if username == current_user and not active:
        return "You cannot deactivate your own account."
    with SessionLocal() as session:
        session.scalar(select(User).where(User.username == username)).is_active = active
        session.commit()
    return None


def reset_password(username: str, password: str) -> str | None:
    if not 8 <= len(password.encode()) <= 72:
        return "Password must be 8 to 72 characters."
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.username == username))
        user.password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        session.commit()
    return None