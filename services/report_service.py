"""Student report card data and PDF."""
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy import select

from database.connection import SessionLocal
from database.models import (AcademicYear, Attendance, ClassSubject, Enrollment,
                             Examination, Mark, SchoolClass, Student, Subject)
from utils.grading import grade, percentage


def enrollment_options() -> dict[int, str]:
    query = (select(Enrollment.id, AcademicYear.name, Student.student_code,
                    Student.full_name)
             .select_from(Enrollment).join(Student).join(AcademicYear)
             .order_by(AcademicYear.name.desc(), Student.student_code))
    with SessionLocal() as session:
        return {i: f"{year} | {code} - {name}"
                for i, year, code, name in session.execute(query)}


def report_card(enrollment_id: int) -> dict:
    with SessionLocal() as session:
        enrollment = session.get(Enrollment, enrollment_id)
        student = session.get(Student, enrollment.student_id)
        school_class = session.get(SchoolClass, enrollment.class_id)
        year = session.get(AcademicYear, enrollment.academic_year_id)

        query = (select(Subject.name, Examination.name, Mark.score,
                        ClassSubject.max_marks, ClassSubject.passing_marks)
                 .select_from(Mark).join(Examination).join(ClassSubject).join(Subject)
                 .where(Mark.enrollment_id == enrollment_id)
                 .order_by(Subject.name, Examination.exam_date))
        marks = [{"Subject": subject, "Exam": exam, "Score": f"{score:g}/{maximum}",
                  "Percentage": percentage(score, maximum),
                  "Grade": grade(score, maximum, passing)}
                 for subject, exam, score, maximum, passing in session.execute(query)]

        days = session.scalars(select(Attendance.status).where(
            Attendance.enrollment_id == enrollment_id)).all()
        attendance = (f"{sum(d != 'Absent' for d in days) / len(days) * 100:.1f}%"
                      if days else "No data")

        return {"name": student.full_name, "code": student.student_code,
                "class": f"{school_class.name} {school_class.section}",
                "year": year.name, "roll": enrollment.roll_number,
                "attendance": attendance, "marks": marks}


def report_pdf(card: dict) -> bytes:
    styles = getSampleStyleSheet()
    buffer = BytesIO()
    lines = [f"Student: {card['name']} ({card['code']})",
             f"Class: {card['class']}, Roll {card['roll']}, Year {card['year']}",
             f"Attendance: {card['attendance']}"]
    story = [Paragraph("Student Report Card", styles["Title"])]
    story += [Paragraph(escape(line), styles["Normal"]) for line in lines]
    story.append(Spacer(1, 16))

    if card["marks"]:
        rows = [list(card["marks"][0])]
        rows += [[str(v) for v in row.values()] for row in card["marks"]]
        table = Table(rows, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2B4BC7")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ]))
        story.append(table)
    else:
        story.append(Paragraph("No marks entered yet.", styles["Normal"]))

    SimpleDocTemplate(buffer, title="Report Card").build(story)
    return buffer.getvalue()