from __future__ import annotations

import hashlib
import json
from typing import Any

from fastapi import HTTPException

from ..adapters import CkiAdapter, MockAdapter, PifAdapter, ValuationAdapter
from ..cache.memory import MemoryCache
from ..models.common import DataSourceMode, ScenarioRunResult, ScenarioStatus
from ..settings import Settings
from .normalize import normalize_view
from .registry import SCENARIO_BY_ID


class ScenarioEngine:
    def __init__(self, settings: Settings, cache: MemoryCache) -> None:
        self.settings = settings
        self.cache = cache
        self.mock = MockAdapter(settings)
        self.cki = CkiAdapter(settings)
        self.valuation = ValuationAdapter(settings)
        self.pif = PifAdapter(settings)

    def list_scenarios(self, product: str | None = None):
        items = list(SCENARIO_BY_ID.values())
        if product:
            items = [s for s in items if s.product.value == product]
        return [self._with_runtime_status(s) for s in items]

    def get_scenario(self, scenario_id: str):
        meta = SCENARIO_BY_ID.get(scenario_id)
        if not meta:
            raise HTTPException(status_code=404, detail="Сценарий не найден")
        return self._with_runtime_status(meta)

    def _adapter_for(self, product: str):
        return {
            "cki": self.cki,
            "valuation": self.valuation,
            "pif": self.pif,
        }[product]

    def _with_runtime_status(self, meta):
        adapter = self._adapter_for(meta.product.value)
        status = meta.status
        if not adapter.is_configured():
            if self.settings.mock_allowed() or self.settings.force_mock:
                status = ScenarioStatus.READY  # ready via mock in non-prod
            else:
                status = ScenarioStatus.NOT_CONFIGURED
        # copy with updated status
        return meta.model_copy(update={"status": status})

    def _validate_params(self, scenario_id: str, params: dict[str, str]) -> dict[str, str]:
        meta = SCENARIO_BY_ID[scenario_id]
        clean: dict[str, str] = {}
        for p in meta.params:
            val = params.get(p.name)
            if p.required and not val:
                raise HTTPException(status_code=400, detail=f"Параметр «{p.label}» обязателен")
            if val is None:
                continue
            allowed = {o.value for o in p.options}
            if p.options and val not in allowed:
                raise HTTPException(
                    status_code=400,
                    detail=f"Выберите значение из списка для параметра «{p.label}»",
                )
            clean[p.name] = val
        # reject unknown keys
        unknown = set(params) - {p.name for p in meta.params}
        if unknown:
            raise HTTPException(status_code=400, detail="Переданы недопустимые параметры")
        return clean

    def _cache_key(self, scenario_id: str, params: dict[str, str], mode: str) -> str:
        blob = json.dumps({"s": scenario_id, "p": params, "m": mode}, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(blob.encode()).hexdigest()

    async def run(self, scenario_id: str, params: dict[str, str], prefer_mock: bool = False) -> ScenarioRunResult:
        meta = self.get_scenario(scenario_id)
        clean = self._validate_params(scenario_id, params)
        adapter = self._adapter_for(meta.product.value)

        use_mock = False
        if prefer_mock or self.settings.force_mock:
            if not self.settings.mock_allowed_safe():
                raise HTTPException(status_code=403, detail="Демонстрационный режим сейчас недоступен")
            use_mock = True
        elif not adapter.is_configured():
            if self.settings.mock_allowed():
                use_mock = True
            else:
                return ScenarioRunResult(
                    scenario_id=scenario_id,
                    status=ScenarioStatus.NOT_CONFIGURED,
                    source_mode=DataSourceMode.NONE,
                    params=clean,
                    message="Подключение к данным ещё не настроено. После настройки доступов здесь появятся живые данные.",
                )

        mode = "MOCK" if use_mock else "LIVE"
        cache_key = self._cache_key(scenario_id, clean, mode)
        cached = self.cache.get(cache_key)
        if cached:
            result = cached.value
            result.cache_hit = True
            return result

        try:
            if use_mock:
                raw_result = await self.mock.fetch(scenario_id, clean)
                source = DataSourceMode.MOCK
            else:
                raw_result = await adapter.fetch(scenario_id, clean)
                source = DataSourceMode.LIVE
        except HTTPException as exc:
            if exc.status_code in {502, 504, 503}:
                return ScenarioRunResult(
                    scenario_id=scenario_id,
                    status=ScenarioStatus.UNAVAILABLE,
                    source_mode=DataSourceMode.NONE,
                    params=clean,
                    message=str(exc.detail),
                )
            raise

        view = normalize_view(scenario_id, raw_result.raw, clean)
        empty = bool(view.get("empty")) or (
            isinstance(view.get("table"), dict)
            and not view["table"].get("rows")
            and view.get("kind") == "table"
            and scenario_id in {"cki-corporate-actions", "cki-payment-calendar"}
        )

        api_view = {
            "method": raw_result.method,
            "path": raw_result.path or meta.api.path,
            "parameters": raw_result.query or clean,
            "docs_url": meta.api.docs_url,
            "auth": meta.api.auth,
            "confirmation_status": meta.api.confirmation_status,
            "response_example": raw_result.raw,
            "source": source.value,
        }

        result = ScenarioRunResult(
            scenario_id=scenario_id,
            status=ScenarioStatus.READY,
            source_mode=source,
            fetched_at=adapter.now(),
            params=clean,
            view=view,
            api_view=api_view,
            is_demo_fixture=source == DataSourceMode.MOCK,
            message="По выбранным параметрам данных нет" if empty else None,
        )
        self.cache.set(cache_key, result, ttl=float(self.settings.cache_ttl_seconds))
        return result

    def product_status(self) -> dict[str, dict[str, Any]]:
        out = {}
        for key, adapter in [("cki", self.cki), ("valuation", self.valuation), ("pif", self.pif)]:
            out[key] = {
                "configured": adapter.is_configured(),
                "mock_fallback_available": self.settings.mock_allowed(),
            }
        return out
