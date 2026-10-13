from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class ProductId(str, Enum):
    CKI = "cki"
    VALUATION = "valuation"
    PIF = "pif"


class ScenarioStatus(str, Enum):
    READY = "READY"
    NOT_CONFIGURED = "NOT_CONFIGURED"
    UNAVAILABLE = "UNAVAILABLE"


class DataSourceMode(str, Enum):
    LIVE = "LIVE"
    MOCK = "MOCK"
    NONE = "NONE"


class ParamType(str, Enum):
    SELECT = "select"
    TEXT = "text"


class ScenarioParamOption(BaseModel):
    value: str
    label: str


class ScenarioParam(BaseModel):
    name: str
    label: str
    type: ParamType = ParamType.SELECT
    required: bool = True
    options: list[ScenarioParamOption] = Field(default_factory=list)
    help_text: str | None = None


class ApiContractInfo(BaseModel):
    method: str = "GET"
    path: str
    docs_url: str
    confirmation_status: Literal["CONFIRMED", "PARTIAL", "UNKNOWN"] = "CONFIRMED"
    auth: str = "см. контракт"
    notes: str | None = None


class ScenarioMeta(BaseModel):
    id: str
    product: ProductId
    route: str
    title: str
    business_task: str
    description: str
    value_what: str
    value_why: str
    value_for_systems: str
    status: ScenarioStatus
    params: list[ScenarioParam]
    api: ApiContractInfo
    visual: Literal["table", "cards", "chart", "timeline", "mixed"] = "table"
    cta_label: str = "Запросить тестовый доступ"


class ScenarioRunRequest(BaseModel):
    params: dict[str, str] = Field(default_factory=dict)


class ScenarioRunResult(BaseModel):
    scenario_id: str
    status: ScenarioStatus
    source_mode: DataSourceMode
    fetched_at: datetime | None = None
    cache_hit: bool = False
    stale: bool = False
    message: str | None = None
    params: dict[str, str] = Field(default_factory=dict)
    view: dict[str, Any] = Field(default_factory=dict)
    api_view: dict[str, Any] = Field(default_factory=dict)
    is_demo_fixture: bool = False


class ProductInfo(BaseModel):
    id: ProductId
    title: str
    short: str
    for_whom: list[str]
    tasks: list[str]
    examples: list[str]
    docs_url: str
    route: str


class AccessRequestInfo(BaseModel):
    mode: str
    url: str | None = None
    email: str | None = None
    configured: bool
    message: str


class HealthResponse(BaseModel):
    status: str
    app: str
    env: str
    mock_allowed: bool
    products: dict[str, dict[str, Any]]


class AnalyticsEvent(BaseModel):
    event: str
    ts: datetime | None = None
    path: str | None = None
    product: str | None = None
    scenario_id: str | None = None
    meta: dict[str, Any] = Field(default_factory=dict)
