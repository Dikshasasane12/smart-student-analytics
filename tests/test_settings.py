from services import settings_service as settings
from utils.grading import grade


def test_grade_limits_can_change():
    assert settings.save({**settings.DEFAULTS, "O": 70}) is not None  # wrong order
    try:
        assert settings.save({**settings.DEFAULTS, "O": 85}) is None
        assert grade(86, 100, 40) == "O"
    finally:
        settings.apply(settings.DEFAULTS)


def test_admin_cannot_deactivate_self():
    assert settings.set_active("admin", False, "admin") is not None
    assert settings.set_active("teacher", False, "admin") is None
    assert not settings.is_active("teacher")