from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from .base import AdapterResult, ProductAdapter


class ValuationAdapter(ProductAdapter):
    product = "valuation"

    def is_configured(self) -> bool:
        return bool(self.settings.cc_demo_base_url.strip()) and self._has_auth()

    def _has_auth(self) -> bool:
        mode = self.settings.cc_auth_mode
        if mode == "none":
            return True
        if mode in {"api_key", "bearer"}:
            return bool(self.settings.cc_demo_api_key)
        if mode == "login_password":
            return bool(self.settings.cc_demo_username and self.settings.cc_demo_password)
        return bool(self.settings.cc_demo_api_key)

    def _base_url(self) -> str:
        return self.settings.cc_demo_base_url.strip()

    def _auth_headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        mode = self.settings.cc_auth_mode
        if mode in {"api_key", "bearer"} and self.settings.cc_demo_api_key:
            headers["Authorization"] = f"Bearer {self.settings.cc_demo_api_key}"
        return headers

    async def fetch(self, scenario_id: str, params: dict[str, str]) -> AdapterResult:
        if not self.is_configured():
            raise HTTPException(status_code=503, detail="Подключение к данным Ценового центра ещё не настроено")
        isin = params.get("isin")
        if not isin:
            raise HTTPException(status_code=400, detail="Укажите разрешённый ISIN")

        if scenario_id == "valuation-api-fields":
            path = "/api/get/valuationnewadd"
            query = {"filter": f'["isin","=","{isin}"]', "limit": 1}
            data = await self._get_json(self._base_url(), path, query)
            return AdapterResult(raw=data, path=path, query=query)

        path = "/api/get/valuationnew"
        if scenario_id == "valuation-history":
            query = {
                "filter": f'["isin","=","{isin}"]',
                "limit": 30,
            }
        else:
            query = {"filter": f'["isin","=","{isin}"]', "limit": 1}
        data = await self._get_json(self._base_url(), path, query)
        return AdapterResult(raw=data, path=path, query=query)
