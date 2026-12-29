"""Load the saved model and make predictions."""
import joblib
import pandas as pd

from ml.train_model import MODEL_PATH
from utils.grading import grade

PASSING_MARKS = 40


def load_model() -> dict | None:
    return joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None


def predict(bundle: dict, values: dict) -> tuple[float, str]:
    """Return the predicted score (0-100) and the estimated grade."""
    values = {**values, "progress_trend":
              values["previous_exam_score"] - values["previous_semester_avg"]}
    row = pd.DataFrame([values])[bundle["features"]]
    score = float(bundle["pipeline"].predict(row)[0])
    score = round(min(max(score, 0.0), 100.0), 1)
    return score, grade(score, 100, PASSING_MARKS)


def importance(bundle: dict) -> pd.Series:
    """Coefficient size (linear models) or importance (tree models)."""
    model = bundle["pipeline"].named_steps["model"]
    weights = getattr(model, "coef_", getattr(model, "feature_importances_", None))
    return pd.Series(weights, index=bundle["features"]).abs().sort_values()


def suggestions(values: dict, score: float) -> list[str]:
    tips = []
    if values["attendance_pct"] < 75:
        tips.append("Improve attendance and attend revision sessions.")
    if values["assignment_completion_pct"] < 70:
        tips.append("Complete pending assignments.")
    if values["practice_test_avg"] < 50:
        tips.append("Take more practice tests on weak topics.")
    if score < 50:
        tips.append("Consult a teacher for extra academic support.")
    return tips or ["Keep up consistent study habits."]