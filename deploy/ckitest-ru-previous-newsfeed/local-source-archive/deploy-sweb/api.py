#!/usr/bin/python3.11
"""CGI entry for CKI Event Radar on SpaceWeb shared hosting."""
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
os.environ.setdefault("RADAR_LIVE_POLL", "false")
os.environ.setdefault("RADAR_HTTP_VERIFY", "false")
os.environ.setdefault("RADAR_CONFIG_DIR", str(ROOT / "config"))
os.environ.setdefault("RADAR_DATA_DIR", str(ROOT / "data"))

from a2wsgi import ASGIMiddleware

from cki_event_radar.app import app as asgi_app

# HTTPoxy (CWE-284 / Bandit B412): CGI maps the Proxy request header to HTTP_PROXY.
# Strip it before handing the environment to WSGI. Do not use wsgiref CGIHandler.
for _proxy_key in ("HTTP_PROXY", "http_proxy", "CGI_HTTP_PROXY"):
    os.environ.pop(_proxy_key, None)


class _UriFix:
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        environ.pop("HTTP_PROXY", None)
        environ.pop("http_proxy", None)
        uri = environ.get("REQUEST_URI") or environ.get("PATH_INFO") or "/"
        path = uri.split("?", 1)[0]
        environ["SCRIPT_NAME"] = ""
        environ["PATH_INFO"] = path or "/"
        return self.app(environ, start_response)


def _run_wsgi_cgi(app) -> None:
    """Minimal CGI-to-WSGI adapter (PEP 3333) without wsgiref.handlers.CGIHandler."""
    environ = {key: value for key, value in os.environ.items() if key.upper() not in {"HTTP_PROXY", "CGI_HTTP_PROXY"}}
    environ["wsgi.version"] = (1, 0)
    environ["wsgi.url_scheme"] = "https" if environ.get("HTTPS", "").lower() in {"1", "on"} else "http"
    environ["wsgi.input"] = sys.stdin.buffer
    environ["wsgi.errors"] = sys.stderr
    environ["wsgi.multithread"] = False
    environ["wsgi.multiprocess"] = True
    environ["wsgi.run_once"] = True
    environ.setdefault("PATH_INFO", "")
    environ.setdefault("SCRIPT_NAME", "")
    environ.setdefault("REQUEST_METHOD", "GET")
    environ.setdefault("SERVER_NAME", "localhost")
    environ.setdefault("SERVER_PORT", "80")
    status_headers: list = []

    def start_response(status, headers, exc_info=None):
        if exc_info:
            try:
                if status_headers:
                    raise exc_info[1]
            finally:
                exc_info = None
        status_headers[:] = [status, headers]
        return lambda chunk: None

    result = app(environ, start_response)
    try:
        status, headers = status_headers
        stdout = sys.stdout.buffer
        stdout.write(f"Status: {status}\r\n".encode("iso-8859-1"))
        for name, value in headers:
            stdout.write(f"{name}: {value}\r\n".encode("iso-8859-1"))
        stdout.write(b"\r\n")
        for chunk in result:
            if chunk:
                stdout.write(chunk)
        stdout.flush()
    finally:
        close = getattr(result, "close", None)
        if close is not None:
            close()


application = _UriFix(ASGIMiddleware(asgi_app))
_run_wsgi_cgi(application)
