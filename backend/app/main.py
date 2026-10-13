from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .api.routes import router
from .analytics.events import AnalyticsSink
from .cache.memory import MemoryCache
from .scenarios.engine import ScenarioEngine
from .security.rate_limit import InMemoryRateLimiter
from .settings import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0", docs_url="/api/docs", redoc_url=None)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
    )

    cache = MemoryCache()
    app.state.settings = settings
    app.state.cache = cache
    app.state.engine = ScenarioEngine(settings, cache)
    app.state.limiter = InMemoryRateLimiter(settings.rate_limit_per_minute)
    app.state.analytics = AnalyticsSink(settings)

    app.include_router(router)

    static_dir = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if static_dir.exists():
        assets = static_dir / "assets"
        if assets.exists():
            app.mount("/assets", StaticFiles(directory=assets), name="assets")
        brand = static_dir / "brand"
        if brand.exists():
            app.mount("/brand", StaticFiles(directory=brand), name="brand")

        @app.get("/{full_path:path}")
        async def spa(full_path: str):
            # Do not hijack API
            if full_path.startswith("api"):
                return {"detail": "Не найдено"}
            index = static_dir / "index.html"
            file_path = static_dir / full_path
            if full_path and file_path.exists() and file_path.is_file():
                return FileResponse(file_path)
            return FileResponse(index)

    return app


app = create_app()
