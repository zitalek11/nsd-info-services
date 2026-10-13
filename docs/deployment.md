# Deployment

## Docker Compose

```bash
cp .env.example .env
# заполните demo URL/credentials при наличии
docker compose up --build -d
```

Healthcheck: `GET /api/health`.

Приложение рассчитано на reverse proxy (TLS терминация снаружи). Не скачивает зависимости при старте контейнера.

## SpaceWeb / ckitest.ru

Стенд: http://ckitest.ru/ (SpaceWeb `77.222.40.49`, Apache `mod_wsgi` Python 3.11).

- Статика + `.htaccess` + `nsd.wsgi` → FTP `/public_html`
- FastAPI (`a2wsgi`) + vendor → `~/nsd-info-services` (как Event Radar `~/radar`)
- Health: http://ckitest.ru/api/health
- Инструкции: `deploy/ckitest-ru/`; бэкап ленты: `deploy/ckitest-ru-previous-newsfeed/`
- Учётные данные FTP только в env (в репозитории не хранятся)

## Переменные

См. `.env.example` и `docs/demo-api-activation.md`.
