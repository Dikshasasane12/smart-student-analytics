"""Assignments, submissions and practice test scores."""
from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from database.models import (Assignment, ClassSubject, Enrollment, PracticeScore,
                             Student, Submission)


def add_assignment(class_subject_id: int, title: str, due_date: date) -> str | None:
    title = title.strip()
    if not title:
        return "Title is required."
    with SessionLocal() as session:
        session.add(Assignment(class_subject_id=class_subject_id,
                               title=title, due_date=due_date))
        try:
            session.commit()
        except IntegrityError:
            return "This assignment already exists."
    return None


def assignment_options(class_subject_id: int) -> dict[int, str]:
    query = (select(Assignment)
             .where(Assignment.class_subject_id == class_subject_id)
             .order_by(Assignment.due_date))
    with SessionLocal() as session:
        return {a.id: f"{a.title} (due {a.due_date:%d-%m-%Y})"
                for a in session.scalars(query)}


def students_for(class_subject_id: int) -> list[dict]:
    with SessionLocal() as session:
        subject = session.get(ClassSubject, class_subject_id)
        query = (select(Enrollment.id, Enrollment.roll_number, Student.full_name)
                 .join(Student)
                 .where(Enrollment.class_id == subject.class_id,
                        Enrollment.academic_year_id == subject.academic_year_id)
                 .order_by(Enrollment.roll_number))
        return [{"enrollment_id": e, "Roll": r, "Student": n}
                for e, r, n in session.execute(query)]


def submitted_ids(assignment_id: int) -> set[int]:
    with SessionLocal() as session:
        return set(session.scalars(select(Submission.enrollment_id).where(
            Submission.assignment_id == assignment_id,
            Submission.submitted.is_(True))))


def save_submissions(assignment_id: int, statuses: dict[int, bool]) -> None:
    with SessionLocal() as session:
        for enrollment_id, done in statuses.items():
            row = session.scalar(select(Submission).where(
                Submission.assignment_id == assignment_id,
                Submission.enrollment_id == enrollment_id))
            if row:
                row.submitted = done
            else:
                session.add(Submission(assignment_id=assignment_id,
                                       enrollment_id=enrollment_id, submitted=done))
        session.commit()


def save_practice(class_subject_id: int, day: date,
                  scores: dict[int, float]) -> str | None:
    if day > date.today():
        return "Date cannot be in the future."
    if any(not 0 <= s <= 100 for s in scores.values()):
        return "Scores must be between 0 and 100."
    with SessionLocal() as session:
        for enrollment_id, score in scores.items():
            row = session.scalar(select(PracticeScore).where(
                PracticeScore.enrollment_id == enrollment_id,
                PracticeScore.class_subject_id == class_subject_id,
                PracticeScore.day == day))
            if row:
                row.score = score
            else:
                session.add(PracticeScore(enrollment_id=enrollment_id,
                                          class_subject_id=class_subject_id,
                                          day=day, score=score))
        session.commit()
    return None


def practice_on(class_subject_id: int, day: date) -> dict[int, float]:
    with SessionLocal() as session:
        return dict(session.execute(
            select(PracticeScore.enrollment_id, PracticeScore.score).where(
                PracticeScore.class_subject_id == class_subject_id,
                PracticeScore.day == day)).all())