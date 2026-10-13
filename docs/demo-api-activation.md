# Активация демо-API

## 1. Где указывать URL

В `.env` или secret manager:

- `CKI_DEMO_BASE_URL` — базовый URL демо-контура ЦКИ (без `/docs`)
- `CC_DEMO_BASE_URL` — базовый URL NSDDATA для Ценового центра
- `PIF_DEMO_BASE_URL` — базовый URL NSDDATA для ПИФ (может совпадать с CC)

Хост должен входить в `ALLOWED_UPSTREAM_HOSTS`.

## 2. API key / token

- `CKI_DEMO_API_KEY`, `CC_DEMO_API_KEY`, `PIF_DEMO_API_KEY`
- Для NSDDATA обычно используется Bearer access_token после login.

## 3. Login / password

- `*_DEMO_USERNAME`, `*_DEMO_PASSWORD`
- Для NSDDATA: `POST /api/auth/login` с `login` + `password` (в примере схемы password может быть apikey).

## 4. Выбор варианта авторизации

- `CKI_AUTH_MODE`: `none` | `api_key` | `bearer` | `basic`
- `CC_AUTH_MODE` / `PIF_AUTH_MODE`: `none` | `api_key` | `bearer` | `login_password`

Не нужно заполнять одновременно все поля — только нужные выбранному режиму.

## 5. Проверка соединения

```bash
curl -s http://localhost:8080/api/health | jq
```

`products.*.configured` должно стать `true` после задания base URL (и auth при необходимости).

## 6. Проверка фактических данных

Откройте сценарий и выполните «Показать данные». `source_mode` должен быть `LIVE`, без баннера Mock Mode.

Сверьте поля с OpenAPI в `docs/openapi/`.

## 7. Включение сценария

Сценарии уже в реестре. После настройки API статус становится READY с live-данными.

Убедитесь, что демо-объекты в `registry.py` соответствуют разрешённым объектам демо-контура.

## 8. Отключение сценария

Временно: уберите base URL / credentials → `NOT_CONFIGURED` в production.

Или удалите/закомментируйте сценарий в `backend/app/scenarios/registry.py`.

## 9. Проверка отсутствия утечки секретов

- В UI режиме «API-ответ» не должно быть password/token.
- `.env` не коммитится.
- `GET /api/health` не возвращает секреты.
- Логи analytics — только event metadata.

## 10. Публичный показ

Перед production-включением подтвердите у владельца продукта, что выбранные демо-объекты разрешены к публичной демонстрации.
