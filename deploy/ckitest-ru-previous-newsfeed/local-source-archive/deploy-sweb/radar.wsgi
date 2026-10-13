"""WSGI entry for SpaceWeb Apache 2.4 + mod_wsgi python3.11."""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Пропишите домашний каталог аккаунта хостинга в RADAR_SWEB_HOME.
# Логин хостинга в репозиторий не записывать.
HOME = Path(os.environ.get("RADAR_SWEB_HOME") or "/home/z/HOSTING_USER")
ROOT = HOME / "radar"

os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "vendor"))
sys.path.insert(0, str(ROOT / "src"))

os.environ.setdefault("RADAR_DATABASE_URL", f"sqlite:///{ROOT / 'data' / 'radar.sqlite'}")
os.environ.setdefault("RADAR_SEED_DEMO", "false")
os.environ.setdefault("RADAR_LIVE_POLL", "true")
os.environ.setdefault("RADAR_HTTP_VERIFY", "false")
os.environ.setdefault("RADAR_CONFIG_DIR", str(ROOT / "config"))
os.environ.setdefault("RADAR_DATA_DIR", str(ROOT / "data"))

for _proxy_key in ("HTTP_PROXY", "http_proxy", "CGI_HTTP_PROXY"):
    os.environ.pop(_proxy_key, None)

from a2wsgi import ASGIMiddleware

from cki_event_radar.app import app as asgi_app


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
# reload 2026-09-29 IB headers + HTTPoxy strip
