"""Examinations and marks."""
from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from database.models import (AcademicYear, ClassSubject, Enrollment, Examination,
                             Mark, SchoolClass, Student, Subject)
from utils.grading import grade, percentage


def class_subject_options() -> dict[int, str]:
    query = (select(ClassSubject.id, AcademicYear.name, SchoolClass.name,
                    SchoolClass.section, Subject.name)
             .select_from(ClassSubject).join(AcademicYear)
             .join(SchoolClass).join(Subject))
    with SessionLocal() as session:
        return {i: f"{y} | {c} {sec} | {sub}"
                for i, y, c, sec, sub in session.execute(query)}


def add_exam(class_subject_id: int, name: str, exam_date: date) -> str | None:
    name = name.strip().title()
    if not name:
        return "Examination name is required."
    with SessionLocal() as session:
        session.add(Examination(class_subject_id=class_subject_id,
                                name=name, exam_date=exam_date))
        try:
            session.commit()
        except IntegrityError:
            return "This examination already exists."
    return None


def exam_options(class_subject_id: int) -> dict[int, str]:
    query = (select(Examination)
             .where(Examination.class_subject_id == class_subject_id)
             .order_by(Examination.exam_date))
    with SessionLocal() as session:
        return {e.id: f"{e.name} ({e.exam_date:%d-%m-%Y})" for e in session.scalars(query)}


def mark_sheet(exam_id: int) -> tuple[list[dict], int]:
    """Return one row per enrolled student, and the maximum marks."""
    with SessionLocal() as session:
        exam = session.get(Examination, exam_id)
        subject = session.get(ClassSubject, exam.class_subject_id)
        query = (select(Enrollment.id, Enrollment.roll_number, Student.full_name, Mark.score)
                 .select_from(Enrollment).join(Student)
                 .outerjoin(Mark, (Mark.enrollment_id == Enrollment.id)
                            & (Mark.examination_id == exam_id))
                 .where(Enrollment.class_id == subject.class_id,
                        Enrollment.academic_year_id == subject.academic_year_id)
                 .order_by(Enrollment.roll_number))
        rows = []
        for enrollment_id, roll, name, score in session.execute(query):
            done = score is not None
            rows.append({
                "enrollment_id": enrollment_id, "Roll": roll, "Student": name,
                "Score": score,
                "Percentage": percentage(score, subject.max_marks) if done else None,
                "Grade": grade(score, subject.max_marks, subject.passing_marks) if done else None,
            })
        return rows, subject.max_marks


def save_marks(exam_id: int, scores: dict[int, float]) -> str | None:
    """Add or update marks. Keys of scores are enrollment ids."""
    rows, max_marks = mark_sheet(exam_id)
    allowed = {r["enrollment_id"] for r in rows}
    if any(e not in allowed or not 0 <= s <= max_marks for e, s in scores.items()):
        return f"Marks must be between 0 and {max_marks} for enrolled students."

    with SessionLocal() as session:
        for enrollment_id, score in scores.items():
            mark = session.scalar(select(Mark).where(
                Mark.enrollment_id == enrollment_id, Mark.examination_id == exam_id))
            if mark:
                mark.score = score
            else:
                session.add(Mark(enrollment_id=enrollment_id,
                                 examination_id=exam_id, score=score))
        session.commit()
    return None