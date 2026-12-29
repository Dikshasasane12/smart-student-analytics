"""Create a synthetic dataset: python -m ml.generate_dataset"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
ROWS = 2500
OUTPUT = Path(__file__).resolve().parent.parent / "data" / "student_performance.csv"


def generate(rows: int = ROWS, seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    def around(base: np.ndarray, spread: float) -> np.ndarray:
        """Add noise and keep the value between 0 and 100."""
        return np.clip(base + rng.normal(0, spread, rows), 0, 100).round(1)

    ability = rng.normal(62, 13, rows)  # hidden, never saved
    attendance = around(78 + 0.3 * (ability - 62), 10)
    completion = around(75 + 0.5 * (ability - 62), 13)
    semester_avg = around(ability, 6)
    subject_score = around(ability, 9)
    previous_exam = around(ability, 8)
    practice_avg = around(ability, 9)
    trend = (previous_exam - semester_avg).round(1)

    # Invented formula: past performance matters most, plus random noise.
    future = around(
        0.30 * previous_exam + 0.20 * subject_score + 0.20 * practice_avg
        + 0.15 * semester_avg + 0.10 * attendance + 0.08 * completion - 3, 6)

    data = pd.DataFrame({
        "previous_exam_score": previous_exam,
        "attendance_pct": attendance,
        "assignment_completion_pct": completion,
        "previous_semester_avg": semester_avg,
        "practice_test_avg": practice_avg,
        "previous_subject_score": subject_score,
        "progress_trend": trend,
        "future_exam_score": future,
    })

    # Blank out about 3% of two columns, to practise handling missing values.
    for column in ["practice_test_avg", "assignment_completion_pct"]:
        data.loc[rng.random(rows) < 0.03, column] = np.nan
    return data


if __name__ == "__main__":
    OUTPUT.parent.mkdir(exist_ok=True)
    frame = generate()
    frame.to_csv(OUTPUT, index=False)
    print(f"Saved {len(frame)} rows to {OUTPUT}")