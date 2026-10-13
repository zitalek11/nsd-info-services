"""Passenger / mod_wsgi alternate entry (same as nsd.wsgi)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

HOME = Path(os.environ.get("NSD_SWEB_HOME") or "/home/z/HOSTING_USER")
ROOT = HOME / "nsd-info-services"

os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "vendor"))
sys.path.insert(0, str(ROOT / "backend"))

os.environ.setdefault("APP_ENV", "production")
os.environ.setdefault("ALLOW_MOCK_MODE", "true")
os.environ.setdefault("FORCE_MOCK", "true")
os.environ.setdefault("PUBLIC_BASE_URL", "http://ckitest.ru")
os.environ.setdefault("CORS_ORIGINS", "http://ckitest.ru,https://ckitest.ru")
os.environ.setdefault("ANALYTICS_LOG_PATH", str(ROOT / "data" / "analytics.jsonl"))

for _proxy_key in ("HTTP_PROXY", "http_proxy", "CGI_HTTP_PROXY"):
    os.environ.pop(_proxy_key, None)

from a2wsgi import ASGIMiddleware

from app.main import app as asgi_app

application = ASGIMiddleware(asgi_app)
