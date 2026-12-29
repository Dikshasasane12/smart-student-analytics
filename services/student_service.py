"""Student business logic."""
import re
from datetime import date

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from database.models import Student


def _validate(code: str, name: str, email: str, phone: str, dob: date) -> str | None:
    if not code or not name:
        return "Student ID and name are required."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Enter a valid email."
    if not re.fullmatch(r"[0-9]{10}", phone):
        return "Phone must be 10 digits."
    if dob >= date.today():
        return "Date of birth must be in the past."
    return None


def add_student(code: str, name: str, email: str, phone: str, dob: date) -> str | None:
    """Save a student. Return an error message, or None on success."""
    code, name = code.strip().upper(), name.strip()
    email, phone = email.strip().lower(), phone.strip()

    error = _validate(code, name, email, phone, dob)
    if error:
        return error

    with SessionLocal() as session:
        session.add(Student(student_code=code, full_name=name, email=email,
                            phone=phone, date_of_birth=dob,
                            enrollment_date=date.today()))
        try:
            session.commit()
        except IntegrityError:
            return "This Student ID or email already exists."
    return None


def list_students(search: str = "") -> list[dict]:
    """Return students whose ID or name contains the search text."""
    query = select(Student).order_by(Student.student_code)
    if search.strip():
        term = search.strip()
        query = query.where(or_(Student.student_code.icontains(term, autoescape=True),
                                Student.full_name.icontains(term, autoescape=True)))
    with SessionLocal() as session:
        return [
            {"Student ID": s.student_code, "Name": s.full_name, "Email": s.email,
             "Phone": s.phone, "Date of birth": s.date_of_birth, "Status": s.status}
            for s in session.scalars(query)
        ]


def update_student(code: str, name: str, email: str, phone: str,
                   dob: date, status: str) -> str | None:
    """Update a student. The Student ID itself never changes."""
    name, email, phone = name.strip(), email.strip().lower(), phone.strip()
    error = _validate(code, name, email, phone, dob)
    if error:
        return error
    if status not in ("Active", "Inactive"):
        return "Choose a valid status."

    with SessionLocal() as session:
        student = session.scalar(select(Student).where(Student.student_code == code))
        if student is None:
            return "Student not found."
        student.full_name, student.email, student.phone = name, email, phone
        student.date_of_birth, student.status = dob, status
        try:
            session.commit()
        except IntegrityError:
            return "This email belongs to another student."
    return None


def delete_student(code: str) -> str | None:
    with SessionLocal() as session:
        student = session.scalar(select(Student).where(Student.student_code == code))
        if student is None:
            return "Student not found."
        session.delete(student)
        try:
            session.commit()
        except IntegrityError:
            return "This student has records. Set the status to Inactive instead."
    return None