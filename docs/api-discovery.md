# API Discovery

Дата выгрузки: 2026-10-13.

## Источники спецификаций

| Продукт | Swagger UI | OpenAPI URL | Статус |
|---------|------------|-------------|--------|
| ЦКИ | https://iss.moex.com/iss/apps/nsd_corp_info/v1/docs#/ | https://iss.moex.com/iss/apps/nsd_corp_info/v1/openapi-swagger.json | CONFIRMED |
| NSDDATA (Ценовой центр, ПИФ и др.) | https://nsddata.ru/ru/products/api/docs#/ | https://nsddata.ru/ru/products/api/scheme | CONFIRMED |

Файлы сохранены в `docs/openapi/`.

## Авторизация (по контракту)

- **ЦКИ OpenAPI**: security schemes в выгруженной спецификации не описаны явно (`security: None`). Фактический режим демо-контура задаётся через `CKI_AUTH_MODE`.
- **NSDDATA**: `Bearer` после `POST /api/auth/login` (`login` + `password`/`apikey`) → `access_token`.

## Реестр сценариев ↔ методов

| Продукт | Сценарий | Метод | Параметры (ключевые) | Поля/схема | Auth | Источник | Статус |
|---------|----------|-------|----------------------|------------|------|----------|--------|
| ЦКИ | Финансовая отчётность | `GET /accounting/{accounting_type}/reports` (+ indicators) | companies/secids, periods | list reports | demo/none | cki-openapi | CONFIRMED |
| ЦКИ | Корпоративные действия (КД) | `GET /corp-actions-new/dividends` | securities, date_from/to | dividend CA | demo/none | cki-openapi | CONFIRMED |
| ЦКИ | Календарь выплат | `GET /calendars/dividends` | securities, begin_date_from/end_date_to | CalendarDividend | demo/none | cki-openapi | CONFIRMED |
| ЦКИ | Профиль эмитента | `GET /info/companies-extended` + `GET /rating/companies` | companies/secids | CompanyExt, CompanyRating | demo/none | cki-openapi | CONFIRMED |
| ЦКИ | Связанные лица | `GET /reporting/affiliates/reports` | company, periods | Affiliate* | demo/none | cki-openapi | CONFIRMED |
| ЦЦ | Оценка инструмента | `GET /api/get/valuationnew` | filter ISIN | ValuationNew | Bearer | nsddata-openapi | CONFIRMED |
| ЦЦ | История оценки | `GET /api/get/valuationnew` | filter ISIN + dates | ValuationNew[] | Bearer | nsddata-openapi | CONFIRMED |
| ЦЦ | Параметры API | `GET /api/get/valuationnewadd` | filter ISIN | ValuationNewAdd | Bearer | nsddata-openapi | CONFIRMED |
| ПИФ | Карточка фонда | `GET /api/v1/pif/funds` | filter ISIN | PIF_Funds | Bearer | nsddata-openapi | CONFIRMED |
| ПИФ | Стоимость пая и СЧА | `GET /api/v1/pif/fund-quotes` | filter ISIN/dates | PIF_Fund_Quotes | Bearer | nsddata-openapi | CONFIRMED |

Дополнительно подтверждён (не в MVP UI): `GET /api/v1/pif/fund-structure` → `PIF_Fund_Structure`.

## Важно

- `/docs` и `/scheme` — документация/спецификация, не бизнес-endpoints.
- Неподтверждённые методы не реализовывались.
- До получения demo credentials живые вызовы не выполняются; UI работает через явно помеченный Mock Mode.
