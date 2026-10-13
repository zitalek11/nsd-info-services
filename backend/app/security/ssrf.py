from __future__ import annotations

from urllib.parse import urlparse

from fastapi import HTTPException


def assert_safe_url(url: str, allowed_hosts: set[str]) -> str:
    """Reject non-http(s) and hosts outside allow-list (SSRF guard)."""
    if not url:
        raise HTTPException(status_code=500, detail="Базовый URL API не задан")
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise HTTPException(status_code=400, detail="Разрешены только http/https")
    host = (parsed.hostname or "").lower()
    if not host:
        raise HTTPException(status_code=400, detail="Некорректный URL")
    if host not in allowed_hosts:
        raise HTTPException(status_code=400, detail="Хост не входит в разрешённый список")
    if parsed.username or parsed.password:
        raise HTTPException(status_code=400, detail="Учётные данные в URL запрещены")
    return url.rstrip("/")
