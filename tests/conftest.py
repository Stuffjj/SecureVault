import pytest

from app import app


@pytest.fixture(autouse=True)
def configure_csrf_for_tests(request):
    previous_value = app.config.get("WTF_CSRF_ENABLED", True)

    # Keep CSRF enabled only for dedicated CSRF tests.
    app.config["WTF_CSRF_ENABLED"] = (
        request.module.__name__.endswith("test_csrf_protection")
    )

    yield

    app.config["WTF_CSRF_ENABLED"] = previous_value