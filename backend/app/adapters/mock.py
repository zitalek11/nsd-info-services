from __future__ import annotations

from typing import Any

from fastapi import HTTPException

from ..fixtures import load_fixture
from .base import AdapterResult, ProductAdapter


SCENARIO_FIXTURES = {
    "cki-financial-statements": ("cki_financial_statements", "/accounting/{accounting_type}/reports"),
    "cki-corporate-actions": ("cki_corporate_actions", "/corp-actions-new/dividends"),
    "cki-payment-calendar": ("cki_payment_calendar", "/calendars/dividends"),
    "cki-issuer-profile": ("cki_issuer_profile", "/info/companies-extended"),
    "cki-related-parties": ("cki_related_parties", "/reporting/affiliates/reports"),
    "valuation-fair-value": ("cc_fair_value", "/api/get/valuationnew"),
    "valuation-history": ("cc_valuation_history", "/api/get/valuationnew"),
    "valuation-api-fields": ("cc_valuation_fields", "/api/get/valuationnewadd"),
    "pif-fund-card": ("pif_fund_card", "/api/v1/pif/funds"),
    "pif-quotes": ("pif_quotes", "/api/v1/pif/fund-quotes"),
}


class MockAdapter(ProductAdapter):
    product = "mock"

    def is_configured(self) -> bool:
        return True

    async def fetch(self, scenario_id: str, params: dict[str, str]) -> AdapterResult:
        if scenario_id not in SCENARIO_FIXTURES:
            raise HTTPException(status_code=404, detail="Сценарий не найден")
        fixture_name, path = SCENARIO_FIXTURES[scenario_id]
        data: dict[str, Any] = load_fixture(fixture_name)
        # Filter corporate actions / calendar by security if provided
        if scenario_id == "cki-corporate-actions" and params.get("security"):
            isin = params["security"]
            items = [i for i in data.get("items", []) if i.get("isin") == isin]
            data = {**data, "items": items}
        if scenario_id == "cki-payment-calendar" and params.get("security"):
            isin = params["security"]
            rows = [i for i in data.get("data", []) if i.get("isin") == isin]
            data = {**data, "data": rows}
        return AdapterResult(raw=data, path=path, query=params, source="MOCK")
