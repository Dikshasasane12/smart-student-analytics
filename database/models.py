"""Database tables."""
from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20), unique=True)

    users: Mapped[list["User"]] = relationship(back_populates="role")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(default=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"))

    role: Mapped[Role] = relationship(back_populates="users")


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_code: Mapped[str] = mapped_column(String(20), unique=True)
    full_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    phone: Mapped[str] = mapped_column(String(10))
    date_of_birth: Mapped[date]
    enrollment_date: Mapped[date]
    status: Mapped[str] = mapped_column(String(10), default="Active")


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    full_name: Mapped[str] = mapped_column(String(100))


class AcademicYear(Base):
    __tablename__ = "academic_years"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(7), unique=True)


class SchoolClass(Base):
    __tablename__ = "classes"
    __table_args__ = (UniqueConstraint("name", "section"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))
    section: Mapped[str] = mapped_column(String(5))


class Subject(Base):
    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(60), unique=True)


class ClassSubject(Base):
    __tablename__ = "class_subjects"
    __table_args__ = (
        UniqueConstraint("class_id", "subject_id", "academic_year_id"),
        CheckConstraint("passing_marks > 0 AND passing_marks <= max_marks"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    academic_year_id: Mapped[int] = mapped_column(ForeignKey("academic_years.id"))
    teacher_id: Mapped[int | None] = mapped_column(ForeignKey("teachers.id"))
    max_marks: Mapped[int]
    passing_marks: Mapped[int]


class Enrollment(Base):
    __tablename__ = "enrollments"
    __table_args__ = (
        UniqueConstraint("student_id", "academic_year_id"),
        UniqueConstraint("academic_year_id", "class_id", "roll_number"),
        CheckConstraint("roll_number > 0"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))
    academic_year_id: Mapped[int] = mapped_column(ForeignKey("academic_years.id"))
    roll_number: Mapped[int]


class Examination(Base):
    __tablename__ = "examinations"
    __table_args__ = (UniqueConstraint("class_subject_id", "name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    class_subject_id: Mapped[int] = mapped_column(ForeignKey("class_subjects.id"))
    name: Mapped[str] = mapped_column(String(50))
    exam_date: Mapped[date]


class Mark(Base):
    __tablename__ = "marks"
    __table_args__ = (
        UniqueConstraint("enrollment_id", "examination_id"),
        CheckConstraint("score >= 0"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    enrollment_id: Mapped[int] = mapped_column(ForeignKey("enrollments.id"))
    examination_id: Mapped[int] = mapped_column(ForeignKey("examinations.id"))
    score: Mapped[float]


class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (
        UniqueConstraint("enrollment_id", "day"),
        CheckConstraint("status IN ('Present', 'Absent', 'Late')"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    enrollment_id: Mapped[int] = mapped_column(ForeignKey("enrollments.id"))
    day: Mapped[date]
    status: Mapped[str] = mapped_column(String(7))

class Assignment(Base):
    __tablename__ = "assignments"
    __table_args__ = (UniqueConstraint("class_subject_id", "title"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    class_subject_id: Mapped[int] = mapped_column(ForeignKey("class_subjects.id"))
    title: Mapped[str] = mapped_column(String(80))
    due_date: Mapped[date]


class Submission(Base):
    __tablename__ = "submissions"
    __table_args__ = (UniqueConstraint("enrollment_id", "assignment_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    enrollment_id: Mapped[int] = mapped_column(ForeignKey("enrollments.id"))
    assignment_id: Mapped[int] = mapped_column(ForeignKey("assignments.id"))
    submitted: Mapped[bool]


class PracticeScore(Base):
    __tablename__ = "practice_scores"
    __table_args__ = (
        UniqueConstraint("enrollment_id", "class_subject_id", "day"),
        CheckConstraint("score >= 0 AND score <= 100"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    enrollment_id: Mapped[int] = mapped_column(ForeignKey("enrollments.id"))
    class_subject_id: Mapped[int] = mapped_column(ForeignKey("class_subjects.id"))
    day: Mapped[date]
    score: Mapped[float]
class Setting(Base):
    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(30), primary_key=True)
    value: Mapped[int]