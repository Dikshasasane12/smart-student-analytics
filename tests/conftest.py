"""Use a throwaway database, never the real one."""
import os
import tempfile
from pathlib import Path


os.environ["DATABASE_URL"] = f"sqlite:///{(Path(tempfile.mkdtemp()) / 'test.db').as_posix()}"
os.environ["ADMIN_PASSWORD"] = "test-pass-1"
os.environ["TEACHER_PASSWORD"] = "test-pass-2"

import pytest

from database.connection import Base, engine

from database.seed import seed


@pytest.fixture(autouse=True)
def fresh_database():
    Base.metadata.drop_all(engine)
    seed()
    yield