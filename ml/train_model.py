"""Compare models and save the best one: python -m ml.train_model"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score,
                             root_mean_squared_error)
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

from ml.generate_dataset import OUTPUT, SEED

TARGET = "future_exam_score"
MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "model.joblib"

MODELS = {
    "Linear Regression": LinearRegression(),
    "Ridge": Ridge(alpha=1.0),
    "Decision Tree": DecisionTreeRegressor(max_depth=6, random_state=SEED),
    "Random Forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=5,
                                           random_state=SEED),
    "Gradient Boosting": GradientBoostingRegressor(random_state=SEED),
}


def build(model) -> Pipeline:
    """Fill missing values and scale, using only the data passed to fit."""
    return Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
        ("model", model),
    ])


def main() -> None:
    data = pd.read_csv(OUTPUT)
    features, target = data.drop(columns=TARGET), data[TARGET]
    x_train, x_test, y_train, y_test = train_test_split(
        features, target, test_size=0.2, random_state=SEED)

    folds = KFold(n_splits=5, shuffle=True, random_state=SEED)
    scores = {}
    for name, model in MODELS.items():
        errors = cross_val_score(build(model), x_train, y_train, cv=folds,
                                 scoring="neg_root_mean_squared_error")
        scores[name] = -errors.mean()
    print("Cross-validation RMSE (lower is better):")
    for name, value in sorted(scores.items(), key=lambda item: item[1]):
        print(f"  {name:<18} {value:.3f}")

    best = min(scores, key=scores.get)
    pipeline = build(MODELS[best]).fit(x_train, y_train)
    predicted = pipeline.predict(x_test)
    metrics = {
        "MAE": mean_absolute_error(y_test, predicted),
        "MSE": mean_squared_error(y_test, predicted),
        "RMSE": root_mean_squared_error(y_test, predicted),
        "R2": r2_score(y_test, predicted),
    }
    baseline = root_mean_squared_error(y_test, x_test["previous_exam_score"])

    print(f"\nSelected: {best}")
    print("Test results:", {k: round(float(v), 3) for k, v in metrics.items()})
    print(f"Baseline RMSE (previous exam score): {baseline:.3f}")

    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump({"pipeline": pipeline, "name": best, "metrics": metrics,
                 "features": list(features.columns)}, MODEL_PATH)
    print(f"Saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()