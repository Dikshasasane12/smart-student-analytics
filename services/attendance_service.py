"""Daily attendance."""
from datetime import date

from sqlalchemy import select

from database.connection import SessionLocal
from database.models import (AcademicYear, Attendance, Enrollment, SchoolClass,
                             Student)

STATUSES = ["Present", "Absent", "Late"]
LOW_ATTENDANCE = 75


def group_options() -> dict[tuple[int, int], str]:
    """Year and class pairs that have enrolled students."""
    query = (select(AcademicYear.id, SchoolClass.id, AcademicYear.name,
                    SchoolClass.name, SchoolClass.section)
             .select_from(Enrollment).join(AcademicYear).join(SchoolClass).distinct())
    with SessionLocal() as session:
        return {(y_id, c_id): f"{year} | {name} {section}"
                for y_id, c_id, year, name, section in session.execute(query)}


def _enrolled(year_id: int, class_id: int):
    return (select(Enrollment.id, Enrollment.roll_number, Student.full_name)
            .join(Student)
            .where(Enrollment.academic_year_id == year_id,
                   Enrollment.class_id == class_id)
            .order_by(Enrollment.roll_number))


def day_sheet(year_id: int, class_id: int, day: date) -> list[dict]:
    with SessionLocal() as session:
        saved = dict(session.execute(
            select(Attendance.enrollment_id, Attendance.status)
            .where(Attendance.day == day)).all())
        return [{"enrollment_id": e, "Roll": roll, "Student": name,
                 "Status": saved.get(e)}
                for e, roll, name in session.execute(_enrolled(year_id, class_id))]


def save_day(day: date, statuses: dict[int, str]) -> str | None:
    if day > date.today():
        return "You cannot mark attendance for a future date."
    if any(s not in STATUSES for s in statuses.values()):
        return "Choose Present, Absent or Late."

    with SessionLocal() as session:
        for enrollment_id, status in statuses.items():
            row = session.scalar(select(Attendance).where(
                Attendance.enrollment_id == enrollment_id, Attendance.day == day))
            if row:
                row.status = status
            else:
                session.add(Attendance(enrollment_id=enrollment_id,
                                       day=day, status=status))
        session.commit()
    return None


def summary(year_id: int, class_id: int) -> list[dict]:
    """Late counts as present. No marked days means no percentage."""
    with SessionLocal() as session:
        result = []
        for enrollment_id, roll, name in session.execute(_enrolled(year_id, class_id)):
            marked = session.scalars(select(Attendance.status).where(
                Attendance.enrollment_id == enrollment_id)).all()
            attended = sum(s != "Absent" for s in marked)
            percent = round(attended / len(marked) * 100, 1) if marked else None
            result.append({
                "Roll": roll, "Student": name, "Days": len(marked),
                "Attended": attended, "Percentage": percent,
                "Alert": "Low" if percent is not None and percent < LOW_ATTENDANCE else "",
            })
        return result