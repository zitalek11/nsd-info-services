# Информационные сервисы НРД

Интерактивная демонстрационная витрина информационных продуктов НРД:

- Центр корпоративной информации (ЦКИ)
- Ценовой центр
- Агрегатор ПИФ

Это инструмент знакомства с данными и проведения демонстраций, а не аналитическая платформа.

## Быстрый старт (локально)

```bash
cp .env.example .env
# ALLOW_MOCK_MODE=true — работа без credentials

python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

# терминал 1 — API
cd backend && uvicorn app.main:app --reload --port 8000

# терминал 2 — UI
cd frontend && npm install && npm run dev
```

Откройте http://localhost:5173

## Docker

```bash
cp .env.example .env
docker compose up --build
```

Откройте http://localhost:8080

В production по умолчанию `ALLOW_MOCK_MODE=false`: без настроенного демо-API сценарии показывают статус «Не настроено», без скрытого mock fallback.

## Подключение демо-API

См. [docs/demo-api-activation.md](docs/demo-api-activation.md).

## Режим демонстрации для сейлзов

Не выводится обычным посетителям. Откройте сценарий с `?demo=1`:

`http://localhost:5173/cki/financial-statements?demo=1`

Клиенту отправляйте ту же ссылку **без** `?demo=1`.

## Документация

- [Концепция продукта](docs/product-concept.md)
- [Каталог клиентских сервисов](docs/service-catalog.md)
- [Корпоративный дизайн](docs/corporate-design.md)
- [Discovery API](docs/api-discovery.md)
- [Пользовательские пути](docs/user-journeys.md)
- [Демо-сценарии](docs/demo-scenarios.md)
- [Архитектура](docs/architecture.md)
- [Безопасность](docs/security.md)
- [Deployment](docs/deployment.md)
- [Открытые вопросы](docs/open-questions.md)

## Тесты

```bash
source .venv/bin/activate
cd backend && PYTHONPATH=. pytest -q
cd ../frontend && npm test
```
