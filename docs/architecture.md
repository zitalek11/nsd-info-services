# Архитектура

```
FRONTEND (React/Vite)
    ↓  /api/*
DEMO BACKEND (FastAPI)
    ↓
SCENARIO ENGINE
    ↓
PRODUCT ADAPTER (CKI / Valuation / PIF)  или  MOCK ADAPTER
    ↓
APPROVED DEMO API
```

## Ключевые компоненты

- `ScenarioEngine` — валидация параметров, выбор адаптера, кеш, нормализация.
- `ProductAdapter` — только allow-listed hosts и фиксированные пути.
- `MemoryCache` — TTL-кеш ответов по ключу сценарий+параметры+режим.
- `AnalyticsSink` — JSONL события (без внешних SDK).

Нет универсального proxy: браузер не может задать URL/method/headers upstream.
