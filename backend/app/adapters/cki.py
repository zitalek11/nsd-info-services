from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from .base import AdapterResult, ProductAdapter


class CkiAdapter(ProductAdapter):
    product = "cki"

    def is_configured(self) -> bool:
        return bool(self.settings.cki_demo_base_url.strip())

    def _base_url(self) -> str:
        return self.settings.cki_demo_base_url.strip()

    def _auth_headers(self) -> dict[str, str]:
        mode = self.settings.cki_auth_mode
        headers: dict[str, str] = {"Accept": "application/json"}
        if mode == "api_key" and self.settings.cki_demo_api_key:
            headers["X-API-Key"] = self.settings.cki_demo_api_key
        elif mode == "bearer" and self.settings.cki_demo_api_key:
            headers["Authorization"] = f"Bearer {self.settings.cki_demo_api_key}"
        elif mode == "basic" and self.settings.cki_demo_username:
            # httpx basic auth preferred — set via Authorization only if key present is wrong;
            # for basic we encode lazily in fetch using httpx auth param — keep header free.
            pass
        return headers

    async def fetch(self, scenario_id: str, params: dict[str, str]) -> AdapterResult:
        if not self.is_configured():
            raise HTTPException(status_code=503, detail="Подключение к данным ЦКИ ещё не настроено")

        mapping = {
            "cki-financial-statements": self._financial,
            "cki-corporate-actions": self._corp_actions,
            "cki-payment-calendar": self._payment_calendar,
            "cki-issuer-profile": self._issuer_profile,
            "cki-related-parties": self._related,
        }
        handler = mapping.get(scenario_id)
        if not handler:
            raise HTTPException(status_code=404, detail="Сценарий ЦКИ не найден")
        return await handler(params)

    async def _financial(self, params: dict[str, str]) -> AdapterResult:
        accounting_type = params.get("accounting_type", "msfo")
        path = f"/accounting/{accounting_type}/reports"
        query: dict[str, Any] = {"limit": 20}
        if params.get("issuer"):
            query["secids"] = params["issuer"]
        if params.get("period"):
            query["periods"] = params["period"]
        data = await self._get_json(self._base_url(), path, query)
        return AdapterResult(raw=data, path=path, query=query)

    async def _corp_actions(self, params: dict[str, str]) -> AdapterResult:
        path = "/corp-actions-new/dividends"
        query: dict[str, Any] = {"limit": 20}
        if params.get("security"):
            query["securities"] = params["security"]
        data = await self._get_json(self._base_url(), path, query)
        return AdapterResult(raw=data, path=path, query=query)

    async def _payment_calendar(self, params: dict[str, str]) -> AdapterResult:
        path = "/calendars/dividends"
        query: dict[str, Any] = {"limit": 20}
        if params.get("security"):
            query["securities"] = params["security"]
        data = await self._get_json(self._base_url(), path, query)
        return AdapterResult(raw=data, path=path, query=query)

    async def _issuer_profile(self, params: dict[str, str]) -> AdapterResult:
        path = "/info/companies-extended"
        query: dict[str, Any] = {"limit": 5}
        if params.get("issuer"):
            query["secids"] = params["issuer"]
        company = await self._get_json(self._base_url(), path, query)
        ratings_path = "/rating/companies"
        ratings_query: dict[str, Any] = {"limit": 20}
        if params.get("issuer"):
            # ratings filter prefers companies ids/inn; keep empty if only ticker known
            pass
        try:
            ratings = await self._get_json(self._base_url(), ratings_path, ratings_query)
        except HTTPException:
            ratings = []
        raw = {"company": company, "ratings": ratings}
        return AdapterResult(raw=raw, path=path, query=query)

    async def _related(self, params: dict[str, str]) -> AdapterResult:
        path = "/reporting/affiliates/reports"
        query: dict[str, Any] = {"limit": 20}
        if params.get("issuer"):
            query["company"] = params["issuer"]
        if params.get("period"):
            query["periods"] = params["period"]
        data = await self._get_json(self._base_url(), path, query)
        return AdapterResult(raw=data, path=path, query=query)
