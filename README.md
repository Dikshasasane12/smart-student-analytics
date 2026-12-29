# Smart Student Management & Academic Analytics System

A Streamlit app to manage students, marks and attendance, show academic analytics
and estimate future exam scores.

## Features
- Login with password hashing (Admin and Teacher accounts)
- Student add, edit, delete and search
- Classes, subjects, enrollment, examinations, marks and grades
- Daily attendance with low-attendance alerts
- Dashboard charts and rule-based academic support
- Score prediction (scikit-learn)
- PDF and CSV reports

## Tech stack
Python, Streamlit, SQLAlchemy, SQLite, Pandas, Plotly, scikit-learn, ReportLab, Pytest

## Architecture
```mermaid
flowchart LR
    UI[views] --> Services[services] --> DB[(SQLite)]
    Services --> Model[Trained model]
```

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env   # then set your own passwords
python -m database.seed
python -m ml.generate_dataset
python -m ml.train_model
python -m streamlit run app.py
```

## Tests
```powershell
python -m pytest
```

## Machine learning results
2,500 synthetic records. Ridge was selected by 5-fold cross-validation.

| Metric (test set) | Value |
|---|---|
| RMSE | 6.44 |
| MAE | 5.19 |
| R² | 0.775 |
| Baseline RMSE (previous exam score) | 9.25 |

## Limitations
- The data is synthetic, so results mostly reflect the formula that generated it.
- Predictions use manually typed values.
- Teacher pages, assignments and a settings screen are not built yet.

## Screenshots
_To be added._

## License
MIT