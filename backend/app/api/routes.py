from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query, Request

from ..analytics.events import AnalyticsSink
from ..models.common import (
    AccessRequestInfo,
    AnalyticsEvent,
    HealthResponse,
    ScenarioRunRequest,
    ScenarioRunResult,
)
from ..scenarios.engine import ScenarioEngine
from ..scenarios.registry import PRODUCTS, PRODUCT_BY_ID
from ..scenarios.service_catalog import SERVICE_CATALOG
from ..security.rate_limit import InMemoryRateLimiter, client_key
from ..settings import Settings, get_settings


router = APIRouter(prefix="/api")


def get_engine(request: Request) -> ScenarioEngine:
    return request.app.state.engine


def get_limiter(request: Request) -> InMemoryRateLimiter:
    return request.app.state.limiter


def get_analytics(request: Request) -> AnalyticsSink:
    return request.app.state.analytics


@router.get("/health", response_model=HealthResponse)
def health(request: Request, settings: Settings = Depends(get_settings), engine: ScenarioEngine = Depends(get_engine)):
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        env=settings.app_env,
        mock_allowed=settings.mock_allowed(),
        products=engine.product_status(),
    )


@router.get("/products")
def products():
    return PRODUCTS


@router.get("/service-catalog")
def service_catalog():
    """Полный каталог клиентских информационных сервисов НРД (не только интерактивные демо)."""
    return SERVICE_CATALOG


@router.get("/products/{product_id}")
def product(product_id: str):
    from fastapi import HTTPException

    try:
        from ..models.common import ProductId

        pid = ProductId(product_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Продукт не найден") from exc
    return PRODUCT_BY_ID[pid]


@router.get("/scenarios")
def scenarios(product: str | None = None, engine: ScenarioEngine = Depends(get_engine)):
    return engine.list_scenarios(product)


@router.get("/scenarios/{scenario_id}")
def scenario(scenario_id: str, engine: ScenarioEngine = Depends(get_engine)):
    return engine.get_scenario(scenario_id)


@router.post("/scenarios/{scenario_id}/run", response_model=ScenarioRunResult)
async def run_scenario(
    scenario_id: str,
    body: ScenarioRunRequest,
    request: Request,
    mock: bool = Query(False, description="Явно запросить Mock Mode (только если разрешён)"),
    engine: ScenarioEngine = Depends(get_engine),
    limiter: InMemoryRateLimiter = Depends(get_limiter),
    analytics: AnalyticsSink = Depends(get_analytics),
):
    limiter.check(client_key(request))
    result = await engine.run(scenario_id, body.params, prefer_mock=mock)
    analytics.track(
        AnalyticsEvent(
            event="scenario_run_success" if result.status.value == "READY" else "scenario_run_state",
            path=str(request.url.path),
            scenario_id=scenario_id,
            product=None,
            meta={"status": result.status.value, "source": result.source_mode.value},
        )
    )
    return result


@router.get("/access-request", response_model=AccessRequestInfo)
def access_request(product: str | None = None, settings: Settings = Depends(get_settings)):
    mode = settings.access_request_mode
    configured = True
    product_label = {
        "cki": "ЦКИ",
        "valuation": "Ценовой центр",
        "pif": "Агрегатор ПИФ",
    }.get(product or "", product or "")
    message = "Если хотите попробовать на своих данных — перейдите на лендинг ЦКИ и оставьте заявку на тестовый доступ."
    url = settings.access_request_url
    email = settings.access_request_email
    if mode == "email":
        message = f"Напишите на {email} — подскажем, как получить тестовый доступ."
        url = f"mailto:{email}?subject=Запрос%20тестового%20доступа%20{product_label}"
    elif mode == "backend_form":
        message = "Форма заявки пока в подготовке. Напишите на datasales@nsd.ru или откройте лендинг ЦКИ."
        url = settings.access_request_url
        configured = True
    if product_label:
        message = f"{message} Интересующий продукт: {product_label}."
    return AccessRequestInfo(mode=mode, url=url, email=email, configured=configured, message=message)


@router.post("/analytics/event")
def analytics_event(
    event: AnalyticsEvent,
    analytics: AnalyticsSink = Depends(get_analytics),
):
    if event.ts is None:
        event.ts = datetime.now(timezone.utc)
    analytics.track(event)
    return {"ok": True}
