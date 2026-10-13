"""WSGI entry for NSD info-services on SpaceWeb Apache + mod_wsgi."""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Set NSD_SWEB_HOME to the hosting account home (e.g. /home/z/<login>). Never commit the real login.
HOME = Path(os.environ.get("NSD_SWEB_HOME") or "/home/z/HOSTING_USER")
ROOT = HOME / "nsd-info-services"

os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "vendor"))
sys.path.insert(0, str(ROOT / "backend"))

os.environ.setdefault("APP_ENV", "production")
os.environ.setdefault("ALLOW_MOCK_MODE", "true")
# Showcase stand: fixtures when upstream demo credentials are absent.
os.environ.setdefault("FORCE_MOCK", "true")
os.environ.setdefault("PUBLIC_BASE_URL", "http://ckitest.ru")
os.environ.setdefault("CORS_ORIGINS", "http://ckitest.ru,https://ckitest.ru")
os.environ.setdefault("ANALYTICS_LOG_PATH", str(ROOT / "data" / "analytics.jsonl"))

for _proxy_key in ("HTTP_PROXY", "http_proxy", "CGI_HTTP_PROXY"):
    os.environ.pop(_proxy_key, None)

from a2wsgi import ASGIMiddleware

from app.main import app as asgi_app


class _UriFix:
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        auth = environ.get("HTTP_AUTHORIZATION") or environ.get("REDIRECT_HTTP_AUTHORIZATION")
        if auth:
            environ["HTTP_AUTHORIZATION"] = auth
        environ.pop("HTTP_PROXY", None)
        environ.pop("http_proxy", None)
        uri = environ.get("REQUEST_URI") or environ.get("PATH_INFO") or "/"
        path = uri.split("?", 1)[0]
        environ["SCRIPT_NAME"] = ""
        environ["PATH_INFO"] = path or "/"
        return self.app(environ, start_response)


application = _UriFix(ASGIMiddleware(asgi_app))

