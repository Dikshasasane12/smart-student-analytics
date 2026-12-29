
from pathlib import Path
import os
from dotenv import load_dotenv

# Find the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Application settings
APP_NAME = "Smart Student Management & Academic Analytics System"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# Database settings
DATABASE_DIR = BASE_DIR / "data"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{(DATABASE_DIR / 'student_management.db').as_posix()}"
)

# Application settings
DEFAULT_ATTENDANCE_THRESHOLD = 75.0
DEFAULT_PASSING_MARKS = 40.0
