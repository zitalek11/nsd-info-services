from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

import httpx
from fastapi import HTTPException

from ..security.secrets import mask_secrets
from ..security.ssrf import assert_safe_url
from ..settings import Settings


@dataclass
class AdapterResult:
    raw: Any
    path: str
    method: str = "GET"
    query: dict[str, Any] | None = None
    source: str = "LIVE"


class ProductAdapter(ABC):
    product: str

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @abstractmethod
    def is_configured(self) -> bool:
        ...

    @abstractmethod
    async def fetch(self, scenario_id: str, params: dict[str, str]) -> AdapterResult:
        ...

    def _base_url(self) -> str:
        raise NotImplementedError

    def _auth_headers(self) -> dict[str, str]:
        return {}

    async def _get_json(self, base_url: str, path: str, query: dict[str, Any] | None = None) -> Any:
        safe_base = assert_safe_url(base_url, self.settings.allowed_hosts)
        # path must be relative, no scheme/host injection
        if path.startswith("http://") or path.startswith("https://") or "://" in path:
            raise HTTPException(status_code=400, detail="Произвольный URL запрещён")
        if not path.startswith("/"):
            path = "/" + path
        url = f"{safe_base}{path}"
        # final host check after join
        host = (urlparse(url).hostname or "").lower()
        if host not in self.settings.allowed_hosts:
            raise HTTPException(status_code=400, detail="Хост не разрешён")

        try:
            async with httpx.AsyncClient(timeout=self.settings.http_timeout_seconds) as client:
                resp = await client.get(url, params=query or {}, headers=self._auth_headers())
        except httpx.TimeoutException as exc:
            raise HTTPException(status_code=504, detail="Сервис слишком долго не отвечает. Попробуйте ещё раз.") from exc
        except httpx.HTTPError as exc:
            raise HTTPException(status_code=502, detail="Не удалось связаться с источником данных.") from exc

        raw = resp.content
        if len(raw) > self.settings.max_response_bytes:
            raise HTTPException(status_code=502, detail="Ответ слишком большой для показа в витрине.")

        if resp.status_code in {401, 403}:
            raise HTTPException(status_code=502, detail="Нет доступа к источнику данных. Проверьте настройки на сервере.")
        if resp.status_code == 404:
            raise HTTPException(status_code=404, detail="По этому запросу данные не найдены.")
        if resp.status_code >= 400:
            raise HTTPException(status_code=502, detail="Источник данных вернул ошибку. Попробуйте позже.")

        try:
            data = resp.json()
        except ValueError as exc:
            raise HTTPException(status_code=502, detail="Источник вернул неожиданный формат ответа.") from exc
        return mask_secrets(data)

    @staticmethod
    def now() -> datetime:
        return datetime.now(timezone.utc)
