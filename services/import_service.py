"""CSV import and export of students."""
from datetime import date

import pandas as pd

from services.student_service import add_student, list_students

COLUMNS = ["student_id", "full_name", "email", "phone", "date_of_birth"]
MAX_ROWS = 1000


def import_students(file) -> tuple[int, list[str]]:
    """Return the number added and a message for each problem."""
    try:
        frame = pd.read_csv(file, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    except (ValueError, UnicodeDecodeError):
        return 0, ["This file could not be read as a CSV."]
    missing = [c for c in COLUMNS if c not in frame.columns]
    if missing:
        return 0, ["Missing columns: " + ", ".join(missing)]
    if len(frame) > MAX_ROWS:
        return 0, [f"Import at most {MAX_ROWS} rows at a time."]

    added, errors = 0, []
    for line, row in enumerate(frame[COLUMNS].to_dict("records"), start=2):
        try:
            dob = date.fromisoformat(row["date_of_birth"].strip())
        except ValueError:
            errors.append(f"Line {line}: date of birth must be YYYY-MM-DD.")
            continue
        error = add_student(row["student_id"], row["full_name"],
                            row["email"], row["phone"], dob)
        if error:
            errors.append(f"Line {line}: {error}")
        else:
            added += 1
    return added, errors


def export_csv() -> str:
    frame = pd.DataFrame(list_students())
    # Stop spreadsheet apps from running a cell as a formula.
    for column in frame.select_dtypes(include=["object", "string"]):
        frame[column] = frame[column].map(
            lambda v: f"'{v}" if isinstance(v, str) and v.startswith(("=", "+", "-", "@")) else v)
    return frame.to_csv(index=False)