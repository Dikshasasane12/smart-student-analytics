"""Teacher accounts and what each teacher may access."""
import bcrypt
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from database.models import ClassSubject, Role, Teacher, User


def create_teacher(name: str, username: str, password: str) -> str | None:
    name, username = name.strip(), username.strip()
    if not name or not username:
        return "Name and username are required."
    if not 8 <= len(password.encode()) <= 72:
        return "Password must be 8 to 72 characters."

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    with SessionLocal() as session:
        role = session.scalar(select(Role).where(Role.name == "Teacher"))
        user = User(username=username, password_hash=hashed,
                    role=role or Role(name="Teacher"))
        try:
            session.add(user)
            session.flush()  # gives the new user an id
            session.add(Teacher(user_id=user.id, full_name=name))
            session.commit()
        except IntegrityError:
            return "This username already exists."
    return None


def teacher_options() -> dict[int, str]:
    with SessionLocal() as session:
        return {t.id: t.full_name for t in session.scalars(
            select(Teacher).order_by(Teacher.full_name))}


def assign_teacher(class_subject_id: int, teacher_id: int) -> None:
    with SessionLocal() as session:
        session.get(ClassSubject, class_subject_id).teacher_id = teacher_id
        session.commit()


def _assigned(username: str) -> list[ClassSubject]:
    query = (select(ClassSubject)
             .join(Teacher, ClassSubject.teacher_id == Teacher.id)
             .join(User, Teacher.user_id == User.id)
             .where(User.username == username))
    with SessionLocal() as session:
        return list(session.scalars(query))


def allowed_subjects(user: dict, options: dict) -> dict:
    """Admin sees everything, a teacher only assigned class subjects."""
    if user["role"] == "Admin":
        return options
    ids = {row.id for row in _assigned(user["username"])}
    return {key: label for key, label in options.items() if key in ids}


def allowed_groups(user: dict, options: dict) -> dict:
    """Same rule for (year, class) pairs."""
    if user["role"] == "Admin":
        return options
    pairs = {(row.academic_year_id, row.class_id) for row in _assigned(user["username"])}
    return {key: label for key, label in options.items() if key in pairs}