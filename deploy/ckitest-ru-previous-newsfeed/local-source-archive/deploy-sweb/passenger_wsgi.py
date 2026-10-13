"""WSGI entry if SpaceWeb Apache is switched to mod_wsgi / Passenger."""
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

application = ASGIMiddleware(asgi_app)
