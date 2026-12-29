from datetime import date

from services import academic_service as academics
from services import assignment_service, marks_service, records_service
from services.student_service import add_student


def test_features_ignore_later_records():
    add_student("s1", "A", "a@example.com", "9000000001", date(2006, 1, 1))
    academics.add_year("2026-27")
    academics.add_class("FY CS", "A")
    academics.add_subject("Python")
    academics.assign_subject(1, 1, 1, 50, 20)
    academics.enroll(1, 1, 1, 1)
    marks_service.add_exam(1, "First", date(2026, 9, 1))
    marks_service.add_exam(1, "Later", date(2026, 11, 1))
    marks_service.save_marks(1, {1: 40})
    marks_service.save_marks(2, {1: 10})
    assignment_service.add_assignment(1, "HW", date(2026, 9, 5))
    assignment_service.save_submissions(1, {1: True})

    found = records_service.features(1, 1, date(2026, 10, 1))

    assert found["previous_exam_score"] == 80.0
    assert found["assignment_completion_pct"] == 100.0
    assert found["attendance_pct"] is None