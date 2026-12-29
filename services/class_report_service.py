"""Class-level analytics."""
import pandas as pd
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import (ClassSubject, Enrollment, Examination, Mark, Student,
                             Subject)
from services import attendance_service
from utils.grading import grade


def class_marks(year_id: int, class_id: int) -> pd.DataFrame:
    """One row per mark for a class in one year."""
    query = (select(Enrollment.roll_number.label("Roll"),
                    Student.full_name.label("Student"),
                    Subject.name.label("Subject"),
                    Examination.name.label("Exam"),
                    Mark.score, ClassSubject.max_marks, ClassSubject.passing_marks)
             .select_from(Mark).join(Enrollment).join(Student)
             .join(Examination).join(ClassSubject).join(Subject)
             .where(Enrollment.academic_year_id == year_id,
                    Enrollment.class_id == class_id)
             .order_by(Examination.exam_date))
    with SessionLocal() as session:
        frame = pd.DataFrame(session.execute(query).mappings().all())
    if frame.empty:
        return frame
    frame["Percentage"] = frame["score"] / frame["max_marks"] * 100
    frame["Grade"] = [grade(s, m, p) for s, m, p in
                      zip(frame["score"], frame["max_marks"], frame["passing_marks"])]
    return frame


def subject_summary(marks: pd.DataFrame) -> pd.DataFrame:
    """Hardest subject (lowest average) first."""
    summary = marks.groupby("Subject")["Percentage"].agg(["mean", "median", "max", "min"])
    summary.columns = ["Average", "Median", "Highest", "Lowest"]
    summary["Pass %"] = marks.assign(ok=marks["Grade"] != "F").groupby("Subject")["ok"].mean() * 100
    return summary.round(1).sort_values("Average").reset_index()


def student_summary(year_id: int, class_id: int, marks: pd.DataFrame) -> pd.DataFrame:
    """Average marks and attendance for every enrolled student."""
    attendance = pd.DataFrame(attendance_service.summary(year_id, class_id))
    result = attendance[["Roll", "Student", "Percentage"]].rename(
        columns={"Percentage": "Attendance %"})
    averages = {} if marks.empty else marks.groupby("Roll")["Percentage"].mean().round(1)
    result["Average marks %"] = result["Roll"].map(averages)
    return result