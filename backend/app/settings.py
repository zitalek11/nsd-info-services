from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


AuthMode = Literal["none", "api_key", "bearer", "basic", "login_password"]
AccessMode = Literal["official_link", "email", "backend_form"]
AppEnv = Literal["development", "staging", "production"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: AppEnv = "development"
    app_name: str = "Информационные сервисы НРД"
    allow_mock_mode: bool = True
    force_mock: bool = False
    public_base_url: str = "http://localhost:8080"
    cors_origins: str = "http://localhost:5173,http://localhost:8080"

    rate_limit_per_minute: int = 60
    cache_ttl_seconds: int = 300
    http_timeout_seconds: float = 15.0
    max_response_bytes: int = 1_048_576

    cki_demo_base_url: str = ""
    cki_demo_api_key: str = ""
    cki_demo_username: str = ""
    cki_demo_password: str = ""
    cki_auth_mode: AuthMode = "none"

    cc_demo_base_url: str = ""
    cc_demo_api_key: str = ""
    cc_demo_username: str = ""
    cc_demo_password: str = ""
    cc_auth_mode: AuthMode = "bearer"

    pif_demo_base_url: str = ""
    pif_demo_api_key: str = ""
    pif_demo_username: str = ""
    pif_demo_password: str = ""
    pif_auth_mode: AuthMode = "bearer"

    access_request_url: str = "https://www.moex.com/tsentr-korporativnoj-informatsii"
    access_request_email: str = "datasales@nsd.ru"
    access_request_mode: AccessMode = "official_link"

    analytics_enabled: bool = True
    analytics_log_path: str = "./data/analytics.jsonl"

    # Hard allow-list of upstream hosts (SSRF protection). Empty base URL → not used.
    allowed_upstream_hosts: str = Field(
        default="iss.moex.com,nsddata.ru,api.nsddata.ru,demo.nsddata.ru,localhost,127.0.0.1"
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def allowed_hosts(self) -> set[str]:
        return {h.strip().lower() for h in self.allowed_upstream_hosts.split(",") if h.strip()}

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    def mock_allowed(self) -> bool:
        if self.is_production and not self.allow_mock_mode:
            return False
        if self.force_mock and self.mock_allowed_safe():
            return True
        return self.allow_mock_mode and not self.is_production

    def mock_allowed_safe(self) -> bool:
        # Never silently mock in production unless explicitly allow_mock_mode=true
        # (still requires FORCE_MOCK and will be labeled).
        if self.is_production and not self.allow_mock_mode:
            return False
        return True


@lru_cache
def get_settings() -> Settings:
    return Settings()
