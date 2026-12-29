"""Numbers for the dashboard."""
import pandas as pd
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import (AcademicYear, ClassSubject, Examination, Mark,
                             SchoolClass, Subject)


def marks_frame() -> pd.DataFrame:
    """One row per entered mark, with percentage and pass/fail."""
    query = (select(AcademicYear.name.label("Year"),
                    SchoolClass.name.label("Class"),
                    SchoolClass.section.label("Section"),
                    Subject.name.label("Subject"),
                    Mark.score, ClassSubject.max_marks, ClassSubject.passing_marks)
             .select_from(Mark)
             .join(Examination).join(ClassSubject)
             .join(AcademicYear).join(SchoolClass).join(Subject))
    with SessionLocal() as session:
        rows = session.execute(query).mappings().all()

    frame = pd.DataFrame(rows)
    if not frame.empty:
        frame["Percentage"] = frame["score"] / frame["max_marks"] * 100
        frame["Passed"] = frame["score"] >= frame["passing_marks"]
    return frame