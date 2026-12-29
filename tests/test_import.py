from io import BytesIO

from services.import_service import import_students
from services.student_service import list_students


def test_import_skips_bad_rows():
    csv = (b"student_id,full_name,email,phone,date_of_birth\n"
           b"S1,Good,good@example.com,9000000001,2006-01-01\n"
           b"S1,Duplicate,other@example.com,9000000002,2006-01-01\n"
           b"S3,Bad Date,bad@example.com,9000000003,01-01-2006\n")

    added, errors = import_students(BytesIO(csv))

    assert added == 1
    assert len(errors) == 2
    assert len(list_students()) == 1