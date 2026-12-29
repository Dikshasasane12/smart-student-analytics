from services import academic_service as academics
from services import manage_service


def test_rename_and_delete_are_safe():
    academics.add_subject("Python")
    academics.add_subject("SQL")
    assert manage_service.rename("Subject", 1, "sql") is not None
    academics.add_year("2026-27")
    academics.add_class("FY CS", "A")
    academics.assign_subject(1, 1, 1, 100, 40)
    assert manage_service.delete("Subject", 1) is not None  # in use
    assert manage_service.delete("Subject", 2) is None