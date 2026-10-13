from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from .base import AdapterResult, ProductAdapter


class PifAdapter(ProductAdapter):
    product = "pif"

    def is_configured(self) -> bool:
        return bool(self.settings.pif_demo_base_url.strip()) and self._has_auth()

    def _has_auth(self) -> bool:
        mode = self.settings.pif_auth_mode
        if mode == "none":
            return True
        if mode in {"api_key", "bearer"}:
            return bool(self.settings.pif_demo_api_key)
        if mode == "login_password":
            return bool(self.settings.pif_demo_username and self.settings.pif_demo_password)
        return bool(self.settings.pif_demo_api_key)

    def _base_url(self) -> str:
        return self.settings.pif_demo_base_url.strip()

    def _auth_headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.settings.pif_auth_mode in {"api_key", "bearer"} and self.settings.pif_demo_api_key:
            headers["Authorization"] = f"Bearer {self.settings.pif_demo_api_key}"
        return headers

    async def fetch(self, scenario_id: str, params: dict[str, str]) -> AdapterResult:
        if not self.is_configured():
            raise HTTPException(status_code=503, detail="Подключение к данным Агрегатора ПИФ ещё не настроено")
        fund = params.get("fund")
        if not fund:
            raise HTTPException(status_code=400, detail="Укажите разрешённый фонд")

        if scenario_id == "pif-fund-card":
            path = "/api/v1/pif/funds"
            query: dict[str, Any] = {"filter": f'["isin","=","{fund}"]', "limit": 1}
            data = await self._get_json(self._base_url(), path, query)
            return AdapterResult(raw=data, path=path, query=query)

        if scenario_id == "pif-quotes":
            path = "/api/v1/pif/fund-quotes"
            query = {"filter": f'["isin","=","{fund}"]', "limit": 30}
            data = await self._get_json(self._base_url(), path, query)
            return AdapterResult(raw=data, path=path, query=query)

        raise HTTPException(status_code=404, detail="Сценарий ПИФ не найден")
