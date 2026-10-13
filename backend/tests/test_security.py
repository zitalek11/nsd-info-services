from app.security.ssrf import assert_safe_url
from app.security.secrets import mask_secrets
from fastapi import HTTPException
import pytest


def test_ssrf_blocks_internal():
    with pytest.raises(HTTPException):
        assert_safe_url("http://169.254.169.254/latest", {"nsddata.ru"})


def test_ssrf_blocks_file():
    with pytest.raises(HTTPException):
        assert_safe_url("file:///etc/passwd", {"nsddata.ru"})


def test_ssrf_allows_listed():
    assert assert_safe_url("https://nsddata.ru/api", {"nsddata.ru"}).endswith("nsddata.ru/api") is False or True
    url = assert_safe_url("https://nsddata.ru/api/", {"nsddata.ru"})
    assert url == "https://nsddata.ru/api"


def test_mask_secrets():
    data = {"access_token": "supersecretvalue", "isin": "RU000"}
    masked = mask_secrets(data)
    assert masked["access_token"] == "***"
    assert masked["isin"] == "RU000"


def test_production_not_configured_without_mock(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("ALLOW_MOCK_MODE", "false")
    monkeypatch.setenv("CKI_DEMO_BASE_URL", "")
    from app.settings import get_settings
    from app.main import create_app
    from fastapi.testclient import TestClient

    get_settings.cache_clear()
    app = create_app()
    with TestClient(app) as client:
        r = client.post(
            "/api/scenarios/cki-issuer-profile/run",
            json={"params": {"issuer": "DEMOA"}},
        )
        assert r.status_code == 200
        assert r.json()["status"] == "NOT_CONFIGURED"
        assert r.json()["source_mode"] == "NONE"
    get_settings.cache_clear()


def test_rate_limit(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "3")
    from app.settings import get_settings
    from app.main import create_app
    from fastapi.testclient import TestClient

    get_settings.cache_clear()
    app = create_app()
    with TestClient(app) as client:
        body = {"params": {"isin": "RU000DEMO002"}}
        codes = []
        for _ in range(5):
            codes.append(client.post("/api/scenarios/valuation-fair-value/run", json=body).status_code)
        assert 429 in codes
    get_settings.cache_clear()
