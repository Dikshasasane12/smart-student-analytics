"""Academic years, classes, subjects and enrollments."""
import re

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from database.models import (AcademicYear, ClassSubject, Enrollment,
                             SchoolClass, Student, Subject)


def _save(row, duplicate_message: str) -> str | None:
    with SessionLocal() as session:
        session.add(row)
        try:
            session.commit()
        except IntegrityError:
            return duplicate_message
    return None


def add_year(name: str) -> str | None:
    name = name.strip()
    match = re.fullmatch(r"(\d{4})-(\d{2})", name)
    if not match or (int(match[1]) + 1) % 100 != int(match[2]):
        return "Use the format 2026-27."
    return _save(AcademicYear(name=name), "This year already exists.")


def add_class(name: str, section: str) -> str | None:
    name, section = name.strip().upper(), section.strip().upper()
    if not name or not section:
        return "Class and section are required."
    return _save(SchoolClass(name=name, section=section), "This class already exists.")


def add_subject(name: str) -> str | None:
    name = " ".join(name.split())
    if not name:
        return "Subject name is required."
    with SessionLocal() as session:
        names = session.scalars(select(Subject.name)).all()
    if name.lower() in (n.lower() for n in names):
        return "This subject already exists."
    return _save(Subject(name=name), "This subject already exists.")


def assign_subject(class_id: int, subject_id: int, year_id: int,
                   max_marks: int, passing_marks: int) -> str | None:
    if not 0 < passing_marks <= max_marks:
        return "Passing marks must be between 1 and maximum marks."
    row = ClassSubject(class_id=class_id, subject_id=subject_id,
                       academic_year_id=year_id, max_marks=max_marks,
                       passing_marks=passing_marks)
    return _save(row, "This subject is already assigned to that class and year.")


def enroll(student_id: int, class_id: int, year_id: int, roll: int) -> str | None:
    if roll <= 0:
        return "Roll number must be positive."
    row = Enrollment(student_id=student_id, class_id=class_id,
                     academic_year_id=year_id, roll_number=roll)
    return _save(row, "Student is already enrolled this year, or the roll number is taken.")


def options() -> dict[str, dict[int, str]]:
    """Return {id: label} choices for the drop-downs."""
    with SessionLocal() as session:
        return {
            "years": {y.id: y.name for y in session.scalars(
                select(AcademicYear).order_by(AcademicYear.name.desc()))},
            "classes": {c.id: f"{c.name} - {c.section}" for c in session.scalars(
                select(SchoolClass).order_by(SchoolClass.name, SchoolClass.section))},
            "subjects": {s.id: s.name for s in session.scalars(
                select(Subject).order_by(Subject.name))},
            "students": {s.id: f"{s.student_code} - {s.full_name}" for s in session.scalars(
                select(Student).where(Student.status == "Active")
                .order_by(Student.student_code))},
        }


def list_enrollments() -> list[dict]:
    query = (select(AcademicYear.name, SchoolClass.name, SchoolClass.section,
                    Enrollment.roll_number, Student.full_name)
             .select_from(Enrollment).join(AcademicYear).join(SchoolClass).join(Student)
             .order_by(AcademicYear.name, SchoolClass.name, SchoolClass.section,
                       Enrollment.roll_number))
    with SessionLocal() as session:
        return [{"Year": y, "Class": c, "Section": s, "Roll": r, "Student": n}
                for y, c, s, r, n in session.execute(query)]