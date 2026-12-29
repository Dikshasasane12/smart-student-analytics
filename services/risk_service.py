"""Rule-based academic support indicator. Uses academic records only."""
import pandas as pd
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import ClassSubject, Enrollment, Examination, Mark
from services import attendance_service

RULES = {"fail_average": 40, "low_average": 50, "critical_attendance": 60,
         "low_attendance": 75, "decline": 10, "high_average": 75,
         "high_attendance": 85}


def classify(average: float | None, attendance: float | None,
             change: float | None) -> tuple[str, list[str]]:
    reasons = []
    if average is not None and average < RULES["low_average"]:
        reasons.append(f"Average marks are {average:.1f}%")
    if attendance is not None and attendance < RULES["low_attendance"]:
        reasons.append(f"Attendance is {attendance:.1f}%")
    if change is not None and change <= -RULES["decline"]:
        reasons.append(f"Marks fell by {-change:.1f} points")

    critical = ((average is not None and average < RULES["fail_average"])
                or (attendance is not None and attendance < RULES["critical_attendance"]))
    if critical or len(reasons) >= 2:
        return "Needs immediate academic support", reasons
    if reasons:
        return "Needs support", reasons
    if average is None or attendance is None:
        return "Not enough data", ["Marks or attendance are missing"]
    if average >= RULES["high_average"] and attendance >= RULES["high_attendance"]:
        return "High performance", ["Strong marks and attendance"]
    return "On track", ["No warning rule matched"]


def _exam_averages(year_id: int, class_id: int) -> pd.DataFrame:
    """Average percentage per roll number for each examination date."""
    query = (select(Enrollment.roll_number.label("roll"),
                    Examination.exam_date.label("day"),
                    Mark.score, ClassSubject.max_marks)
             .select_from(Mark).join(Enrollment).join(Examination).join(ClassSubject)
             .where(Enrollment.academic_year_id == year_id,
                    Enrollment.class_id == class_id))
    with SessionLocal() as session:
        frame = pd.DataFrame(session.execute(query).mappings().all())
    if frame.empty:
        return frame
    frame["percent"] = frame["score"] / frame["max_marks"] * 100
    return frame.groupby(["roll", "day"], as_index=False)["percent"].mean()


def report(year_id: int, class_id: int) -> list[dict]:
    marks = _exam_averages(year_id, class_id)
    rows = []
    for student in attendance_service.summary(year_id, class_id):
        average = change = None
        if not marks.empty:
            own = marks[marks["roll"] == student["Roll"]].sort_values("day")["percent"]
            if len(own):
                average = float(own.mean())
            if len(own) >= 2:  # latest exam date against the one before
                change = float(own.iloc[-1] - own.iloc[-2])
        category, reasons = classify(average, student["Percentage"], change)
        rows.append({"Roll": student["Roll"], "Student": student["Student"],
                     "Category": category, "Reasons": "; ".join(reasons)})
    return rows