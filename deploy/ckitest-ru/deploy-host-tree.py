#!/usr/bin/env python3
"""Upload SpaceWeb app tree (~/nsd-info-services) + patched WSGI into public_html.

Env (never print secrets):
  FTP_HOST   default 77.222.40.49
  FTP_USER   required
  FTP_PASS   required
  FTP_REMOTE default /public_html
  NSD_SWEB_HOME  default /home/z/<FTP_USER>  (filesystem path Apache sees)
"""
from __future__ import annotations

import ftplib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOST_TREE = HERE / "host-tree" / "nsd-info-services"
PACKAGE = HERE / "package"
SWEB = HERE / "sweb"

HOST = os.environ.get("FTP_HOST", "77.222.40.49")
USER = os.environ["FTP_USER"]
PASSWORD = os.environ["FTP_PASS"]
REMOTE_WEB = os.environ.get("FTP_REMOTE", "/public_html")
REMOTE_APP = "/nsd-info-services"
SWEB_HOME = os.environ.get("NSD_SWEB_HOME") or f"/home/z/{USER}"


def ensure_dir(ftp: ftplib.FTP, remote_dir: str) -> None:
    parts = [p for p in remote_dir.split("/") if p]
    path = ""
    for part in parts:
        path += "/" + part
        try:
            ftp.mkd(path)
        except ftplib.error_perm:
            pass


def upload_file(ftp: ftplib.FTP, local: Path, remote: str) -> None:
    ensure_dir(ftp, str(Path(remote).parent).replace("\\", "/"))
    with local.open("rb") as fh:
        ftp.storbinary(f"STOR {remote}", fh)
    print(remote)


def render_wsgi(template: Path) -> bytes:
    text = template.read_text(encoding="utf-8")
    text = text.replace(
        'Path(os.environ.get("NSD_SWEB_HOME") or "/home/z/HOSTING_USER")',
        f'Path("{SWEB_HOME}")',
    )
    text = text.replace(
        "Path(os.environ.get(\"NSD_SWEB_HOME\") or \"/home/z/HOSTING_USER\")",
        f'Path("{SWEB_HOME}")',
    )
    if f'Path("{SWEB_HOME}")' not in text and "HOSTING_USER" in text:
        raise SystemExit(f"failed to patch home path in {template}")
    if "FORCE_MOCK" not in text:
        text = text.replace(
            'os.environ.setdefault("ALLOW_MOCK_MODE", "true")\n',
            'os.environ.setdefault("ALLOW_MOCK_MODE", "true")\n'
            'os.environ.setdefault("FORCE_MOCK", "true")\n',
        )
    return text.encode("utf-8")


def upload_bytes(ftp: ftplib.FTP, data: bytes, remote: str) -> None:
    import io

    ensure_dir(ftp, str(Path(remote).parent).replace("\\", "/"))
    ftp.storbinary(f"STOR {remote}", io.BytesIO(data))
    print(remote)


def main() -> int:
    if not HOST_TREE.is_dir():
        print("host-tree missing; build vendor+backend first", file=sys.stderr)
        return 1

    ftp = ftplib.FTP()
    ftp.connect(HOST, 21, timeout=60)
    ftp.login(USER, PASSWORD)
    ftp.set_pasv(True)
    print("cwd", ftp.pwd(), "app→", REMOTE_APP, "web→", REMOTE_WEB)

    files = [p for p in HOST_TREE.rglob("*") if p.is_file()]
    for local in files:
        # skip pip scripts / caches
        rel = local.relative_to(HOST_TREE).as_posix()
        if rel.startswith("vendor/bin/") or "__pycache__" in rel or rel.endswith(".pyc"):
            continue
        upload_file(ftp, local, f"{REMOTE_APP}/{rel}")

    # Patched WSGI into public_html (and keep .htaccess from package if present)
    upload_bytes(ftp, render_wsgi(SWEB / "nsd.wsgi"), f"{REMOTE_WEB}/nsd.wsgi")
    upload_bytes(ftp, render_wsgi(SWEB / "passenger_wsgi.py"), f"{REMOTE_WEB}/passenger_wsgi.py")
    ht = PACKAGE / ".htaccess"
    if ht.exists():
        upload_file(ftp, ht, f"{REMOTE_WEB}/.htaccess")
    else:
        upload_file(ftp, SWEB / ".htaccess", f"{REMOTE_WEB}/.htaccess")

    try:
        ftp.voidcmd(f"SITE CHMOD 755 {REMOTE_WEB}/nsd.wsgi")
        ftp.voidcmd(f"SITE CHMOD 755 {REMOTE_WEB}/passenger_wsgi.py")
    except ftplib.error_perm as exc:
        print("chmod skipped:", exc)

    ftp.quit()
    print(f"done: uploaded app files + WSGI to {REMOTE_WEB}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
