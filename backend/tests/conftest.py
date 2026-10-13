import os

import pytest
from fastapi.testclient import TestClient

# Force safe test env before app import
os.environ["APP_ENV"] = "development"
os.environ["ALLOW_MOCK_MODE"] = "true"
os.environ["FORCE_MOCK"] = "false"
os.environ["CKI_DEMO_BASE_URL"] = ""
os.environ["CC_DEMO_BASE_URL"] = ""
os.environ["PIF_DEMO_BASE_URL"] = ""
os.environ["RATE_LIMIT_PER_MINUTE"] = "1000"
os.environ["ANALYTICS_LOG_PATH"] = "./data/test-analytics.jsonl"

from app.main import create_app  # noqa: E402
from app.settings import get_settings  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("ANALYTICS_LOG_PATH", str(tmp_path / "analytics.jsonl"))
    get_settings.cache_clear()
    app = create_app()
    with TestClient(app) as c:
        yield c
    get_settings.cache_clear()
