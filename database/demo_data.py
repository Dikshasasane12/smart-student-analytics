"""Fill an empty database with fictional data: python -m database.demo_data"""
import random
from datetime import date, timedelta

from database.seed import seed
from services import academic_service as academics
from services import assignment_service as work
from services import attendance_service, marks_service
from services.student_service import add_student, list_students


def main() -> None:
    seed()
    if list_students() or academics.options()["years"]:
        print("The database already has data, so nothing was added.")
        return

    rng = random.Random(42)
    today = date.today()
    academics.add_year("2026-27")
    academics.add_class("FY CS", "A")
    for subject in ["Python", "SQL", "Maths"]:
        academics.add_subject(subject)
    for subject_id in (1, 2, 3):
        academics.assign_subject(1, subject_id, 1, 100, 40)

    ids = range(1, 16)
    for i in ids:
        add_student(f"S{i:03}", f"Demo Student {i}", f"demo{i}@example.com",
                    f"90000000{i:02}", date(2006, 1, 1) + timedelta(days=20 * i))
        academics.enroll(i, 1, 1, i)
    ability = {i: rng.randint(35, 90) for i in ids}

    def score(i: int) -> int:
        return max(0, min(100, ability[i] + rng.randint(-10, 10)))

    exam_id = 0
    for subject_id in (1, 2, 3):
        for name, age in [("Unit Test", 60), ("Midterm", 20)]:
            marks_service.add_exam(subject_id, name, today - timedelta(days=age))
            exam_id += 1
            marks_service.save_marks(exam_id, {i: score(i) for i in ids})
        work.add_assignment(subject_id, "Practice sheet", today - timedelta(days=10))
        work.save_submissions(subject_id, {i: rng.randint(30, 95) < ability[i] + 15 for i in ids})
        work.save_practice(subject_id, today - timedelta(days=5), {i: score(i) for i in ids})

    for age in range(15, 0, -1):
        attendance_service.save_day(today - timedelta(days=age), {
            i: "Present" if rng.randint(0, 100) < ability[i] + 25 else "Absent" for i in ids})
    print("Demo data added: 15 fictional students.")


if __name__ == "__main__":
    main()