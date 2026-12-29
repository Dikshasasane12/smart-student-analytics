"""Percentage and grade rules."""

# Minimum percentage for each grade, highest first.
GRADES = [(90, "O"), (80, "A+"), (70, "A"), (60, "B+"), (50, "B"), (0, "C")]


def percentage(score: float, max_marks: int) -> float:
    return round(score / max_marks * 100, 2)


def grade(score: float, max_marks: int, passing_marks: int) -> str:
    if score < passing_marks:
        return "F"
    percent = percentage(score, max_marks)
    return next(letter for minimum, letter in GRADES if percent >= minimum)