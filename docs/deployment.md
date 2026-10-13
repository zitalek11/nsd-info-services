# Deployment

## Docker Compose

```bash
cp .env.example .env
# заполните demo URL/credentials при наличии
docker compose up --build -d
```

Healthcheck: `GET /api/health`.

Приложение рассчитано на reverse proxy (TLS терминация снаружи). Не скачивает зависимости при старте контейнера.

## Переменные

См. `.env.example` и `docs/demo-api-activation.md`.
