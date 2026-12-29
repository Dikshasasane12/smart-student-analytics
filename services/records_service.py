"""Build prediction inputs from a student's records before a given date."""
from datetime import date

from sqlalchemy import select

from database.connection import SessionLocal
from database.models import (Assignment, Attendance, ClassSubject, Enrollment,
                             Examination, Mark, PracticeScore, Submission)


def subjects_for(enrollment_id: int, labels: dict[int, str]) -> dict[int, str]:
    """Keep only the class subjects this enrollment belongs to."""
    with SessionLocal() as session:
        enrollment = session.get(Enrollment, enrollment_id)
        ids = set(session.scalars(select(ClassSubject.id).where(
            ClassSubject.class_id == enrollment.class_id,
            ClassSubject.academic_year_id == enrollment.academic_year_id)))
    return {key: label for key, label in labels.items() if key in ids}


def _average(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 1) if values else None


def features(enrollment_id: int, class_subject_id: int, before: date) -> dict:
    """A value is None when there is no record for it."""
    with SessionLocal() as session:
        marks = session.execute(
            select(Examination.class_subject_id, Mark.score, ClassSubject.max_marks)
            .select_from(Mark).join(Examination).join(ClassSubject)
            .where(Mark.enrollment_id == enrollment_id, Examination.exam_date < before)
            .order_by(Examination.exam_date)).all()
        everything = [score / maximum * 100 for _, score, maximum in marks]
        this_subject = [score / maximum * 100 for subject, score, maximum in marks
                        if subject == class_subject_id]

        days = session.scalars(select(Attendance.status).where(
            Attendance.enrollment_id == enrollment_id, Attendance.day < before)).all()

        due = session.scalars(select(Assignment.id).where(
            Assignment.class_subject_id == class_subject_id,
            Assignment.due_date < before)).all()
        done = session.scalars(select(Submission.assignment_id).where(
            Submission.enrollment_id == enrollment_id,
            Submission.submitted.is_(True),
            Submission.assignment_id.in_(due))).all()

        practice = session.scalars(select(PracticeScore.score).where(
            PracticeScore.enrollment_id == enrollment_id,
            PracticeScore.class_subject_id == class_subject_id,
            PracticeScore.day < before)).all()

    return {
        "previous_exam_score": round(this_subject[-1], 1) if this_subject else None,
        "attendance_pct": _average([0 if d == "Absent" else 100 for d in days]),
        "assignment_completion_pct": round(len(done) / len(due) * 100, 1) if due else None,
        "previous_semester_avg": _average(everything),
        "practice_test_avg": _average(list(practice)),
        "previous_subject_score": _average(this_subject),
    }