"""Explore the dataset: python -m ml.eda"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save images without opening windows
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from ml.generate_dataset import OUTPUT

REPORTS = Path(__file__).resolve().parent / "reports"


def main() -> None:
    data = pd.read_csv(OUTPUT)
    REPORTS.mkdir(exist_ok=True)

    print("Shape:", data.shape)
    print("\nData types:\n", data.dtypes)
    print("\nMissing values:\n", data.isna().sum())
    print("\nSummary:\n", data.describe().round(1).T)
    print("\nCorrelation with target:\n",
          data.corr()["future_exam_score"].sort_values(ascending=False).round(2))

    # IQR rule: values far outside the middle 50% are possible outliers.
    q1, q3 = data.quantile(0.25), data.quantile(0.75)
    outliers = (data < q1 - 1.5 * (q3 - q1)) | (data > q3 + 1.5 * (q3 - q1))
    print("\nPossible outliers:\n", outliers.sum())

    data.hist(figsize=(12, 9), bins=30)
    plt.tight_layout()
    plt.savefig(REPORTS / "distributions.png")
    plt.close()

    plt.figure(figsize=(10, 8))
    sns.heatmap(data.corr(), annot=True, fmt=".2f", cmap="Blues")
    plt.tight_layout()
    plt.savefig(REPORTS / "correlation.png")
    plt.close()
    print(f"\nCharts saved in {REPORTS}")


if __name__ == "__main__":
    main()