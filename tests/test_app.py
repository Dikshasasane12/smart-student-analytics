from datetime import date
from importlib import import_module
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from ml.generate_dataset import generate
from ml.train_model import TARGET, build
from services import academic_service as academics
from services import attendance_service, marks_service, report_service
from services.auth import authenticate
from services.risk_service import classify
from services.student_service import (add_student, delete_student, list_students,
                                      update_student)
from services import teacher_service
from sklearn.linear_model import Ridge
from utils.grading import grade

STUDENT = ("s001", "Test Student", "test@example.com", "9000000000", date(2006, 1, 1))
PROJECT_DIR = Path(__file__).resolve().parent.parent


@pytest.fixture
def enrolled():
    add_student(*STUDENT)
    academics.add_year("2026-27")
    academics.add_class("FY CS", "A")
    academics.add_subject("Python")
    academics.assign_subject(1, 1, 1, 100, 40)
    academics.enroll(1, 1, 1, 1)
    marks_service.add_exam(1, "Midterm", date(2026, 10, 1))


def test_login():
    assert authenticate("admin", "test-pass-1")["role"] == "Admin"
    assert authenticate("admin", "wrong") is None


def test_teacher_cannot_open_students_page():
    page = AppTest.from_file("../views/students.py")
    page.session_state["user"] = {"role": "Teacher"}
    page.run()
    assert page.error[0].value == "Only an admin can open this page."


def test_create_update_and_duplicate_student():
    assert add_student(*STUDENT) is None
    assert add_student(*STUDENT) is not None
    assert update_student("S001", "New Name", STUDENT[2], STUDENT[3],
                          STUDENT[4], "Inactive") is None
    assert list_students()[0]["Name"] == "New Name"


def test_invalid_marks_are_rejected(enrolled):
    assert marks_service.save_marks(1, {1: 101}) is not None
    assert marks_service.save_marks(1, {1: -1}) is not None
    assert marks_service.save_marks(1, {1: 80}) is None


def test_attendance_percentage(enrolled):
    attendance_service.save_day(date(2026, 12, 1), {1: "Late"})
    attendance_service.save_day(date(2026, 12, 2), {1: "Absent"})
    assert attendance_service.summary(1, 1)[0]["Percentage"] == 50.0


@pytest.mark.parametrize("score, expected", [(39, "F"), (40, "C"), (90, "O")])
def test_grade(score, expected):
    assert grade(score, 100, 40) == expected


def test_risk_rules():
    assert classify(90, 95, None)[0] == "High performance"
    assert classify(35, 90, None)[0] == "Needs immediate academic support"


def test_model_predicts_a_sensible_score():
    data = generate(rows=300)
    features = data.drop(columns=TARGET)
    model = build(Ridge()).fit(features, data[TARGET])
    assert 0 <= model.predict(features.head(1))[0] <= 100


def test_pdf_report(enrolled):
    pdf = report_service.report_pdf(report_service.report_card(1))
    assert pdf.startswith(b"%PDF")


def test_duplicate_teacher_username():
    assert teacher_service.create_teacher("First Teacher", "teacher2", "pass-1234") is None
    assert teacher_service.create_teacher("Second Teacher", "teacher2", "pass-5678") is not None


def test_duplicate_roll_number_and_enrollment():
    assert add_student(*STUDENT) is None
    academics.add_year("2026-27")
    academics.add_class("FY CS", "A")
    academics.enroll(1, 1, 1, 10) is None

    assert add_student("S002", "Second Student", "second@example.com",
                       "9000000001", date(2006, 2, 1)) is None
    assert academics.enroll(2, 1, 1, 10) is not None
    assert academics.enroll(1, 1, 1, 11) is not None


def test_future_attendance_is_rejected(enrolled):
    assert attendance_service.save_day(date.today().replace(year=date.today().year + 1),
                                       {1: "Present"}) == "You cannot mark attendance for a future date."


def test_update_and_delete_student():
    assert add_student(*STUDENT) is None
    assert update_student("S001", "Updated Student", "updated@example.com",
                          "9111111111", date(2005, 1, 1), "Inactive") is None
    student = next(s for s in list_students() if s["Student ID"] == "S001")
    assert student["Name"] == "Updated Student"
    assert student["Status"] == "Inactive"

    assert delete_student("S001") is None
    assert list_students() == []


def test_teacher_sees_only_assigned_subjects_and_classes():
    assert teacher_service.create_teacher("Assigned Teacher", "teacher2", "pass-1234") is None
    academics.add_year("2026-27")
    academics.add_class("FY CS", "A")
    academics.add_class("FY CS", "B")
    academics.add_subject("Python")
    academics.add_subject("Mathematics")

    assert academics.assign_subject(1, 1, 1, 100, 40) is None
    assert academics.assign_subject(2, 2, 1, 100, 40) is None

    teacher = teacher_service.teacher_options()
    teacher_id = next(key for key, name in teacher.items() if name == "Assigned Teacher")
    teacher_service.assign_teacher(1, teacher_id)

    subject_options = {1: "FY CS - A | Python", 2: "FY CS - B | Mathematics"}
    group_options = {(1, 1): "2026-27 | FY CS - A",
                     (1, 2): "2026-27 | FY CS - B"}
    teacher_user = {"username": "teacher2", "role": "Teacher"}

    assert teacher_service.allowed_subjects(teacher_user, subject_options) == {
        1: "FY CS - A | Python"
    }
    assert teacher_service.allowed_groups(teacher_user, group_options) == {
        (1, 1): "2026-27 | FY CS - A"
    }


def test_every_view_and_service_imports():
    for file in (PROJECT_DIR / "views").glob("*.py"):
        compile(file.read_text(encoding="utf-8"), str(file), "exec")

    for file in (PROJECT_DIR / "services").glob("*.py"):
        if file.name != "__init__.py":
            import_module(f"services.{file.stem}")


def test_registered_pages_exist():
    app_text = (PROJECT_DIR / "app.py").read_text(encoding="utf-8")
    for page_name in ("dashboard", "students", "teachers", "academics", "marks",
                      "attendance", "predictions", "support", "reports"):
        assert f'page("{page_name}"' in app_text
        assert (PROJECT_DIR / "views" / f"{page_name}.py").is_file()


