import pytest
from streamlit.testing.v1 import AppTest

SHARED = ["marks", "attendance", "assignments"]
ADMIN_ONLY = ["students", "student_tools", "teachers", "academics", "manage",
              "analytics", "predictions", "support", "reports", "settings"]


@pytest.mark.parametrize("username, role, pages", [
    ("admin", "Admin", SHARED + ADMIN_ONLY),
    ("teacher", "Teacher", SHARED),
])
def test_pages_open(username, role, pages):
    for name in ["dashboard", *pages]:
        app = AppTest.from_file("../app.py", default_timeout=60)
        app.session_state["user"] = {"username": username, "role": role}
        app.run()
        app.switch_page(f"views/{name}.py").run()
        assert not app.exception, f"{name}: {app.exception}"