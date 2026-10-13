#!/usr/bin/env python3
"""Upload deploy/ckitest-ru/package/ to SpaceWeb ckitest.ru public_html.

Credentials via env only (same pattern as cki-proof/deploy/deploy-ftp.py):
  FTP_HOST   default 77.222.40.49
  FTP_USER   required
  FTP_PASS   required
  FTP_REMOTE default /ckitest_ru/public_html  (confirm in SpaceWeb panel)
"""
from __future__ import annotations

import ftplib
import os
import sys
from pathlib import Path

HOST = os.environ.get("FTP_HOST", "77.222.40.49")
USER = os.environ["FTP_USER"]
PASSWORD = os.environ["FTP_PASS"]
REMOTE_ROOT = os.environ.get("FTP_REMOTE", "/ckitest_ru/public_html")
LOCAL = Path(__file__).resolve().parent / "package"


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


def main() -> int:
    if not LOCAL.is_dir():
        print("package/ missing; run ./deploy/ckitest-ru/build-package.sh", file=sys.stderr)
        return 1
    ftp = ftplib.FTP()
    ftp.connect(HOST, 21, timeout=30)
    ftp.login(USER, PASSWORD)
    ftp.set_pasv(True)
    print("cwd", ftp.pwd())
    try:
        print("nlst", ftp.nlst()[:40])
    except ftplib.error_perm:
        pass
    ensure_dir(ftp, REMOTE_ROOT)
    files = [p for p in LOCAL.rglob("*") if p.is_file()]
    for local in files:
        rel = local.relative_to(LOCAL).as_posix()
        upload_file(ftp, local, f"{REMOTE_ROOT}/{rel}")
    ftp.quit()
    print(f"uploaded {len(files)} files to {REMOTE_ROOT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
