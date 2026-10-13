from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class ServiceCatalogItem(BaseModel):
    id: str
    title: str
    group: str
    description: str
    docs_url: str
    demo_status: Literal["interactive", "listed", "external"]
    demo_route: str | None = None
    source: str
    notes: str | None = None


DOCS_CKI = "https://iss.moex.com/iss/apps/nsd_corp_info/v1/docs#/"
DOCS_NSDDATA = "https://nsddata.ru/ru/products/api/docs#/"
NSDDATA_HOME = "https://nsddata.ru/"

# Полный каталог клиентских информационных сервисов НРД,
# подтверждённый официальным сайтом NSDDATA и/или OpenAPI.
SERVICE_CATALOG: list[ServiceCatalogItem] = [
    ServiceCatalogItem(
        id="cki",
        title="Центр корпоративной информации (ЦКИ)",
        group="Корпоративные данные",
        description="Отчётность, корпоративные действия, профили эмитентов, рейтинги, связанные лица.",
        docs_url=DOCS_CKI,
        demo_status="interactive",
        demo_route="/cki",
        source="OpenAPI ЦКИ + продуктовый фокус витрины",
    ),
    ServiceCatalogItem(
        id="valuation-center",
        title="Ценовой центр — справедливая стоимость",
        group="Оценка и рынок",
        description="Оценочная стоимость финансовых инструментов по методике Ценового центра НРД.",
        docs_url=DOCS_NSDDATA,
        demo_status="interactive",
        demo_route="/valuation",
        source="OpenAPI NSDDATA · Valuation Center",
    ),
    ServiceCatalogItem(
        id="pif-aggregator",
        title="Агрегатор ПИФ",
        group="Фонды",
        description="Сведения о ПИФ, стоимость пая, СЧА, котировки.",
        docs_url="https://nsddata.ru/ru/products/api/docs#/PIF/get_api_v1_pif_fund_quotes",
        demo_status="interactive",
        demo_route="/pif",
        source="OpenAPI NSDDATA · PIF",
    ),
    ServiceCatalogItem(
        id="api-nsd",
        title="API NSD",
        group="Корпоративные данные",
        description="Организации, ценные бумаги, корпоративные действия, справочники, НКД.",
        docs_url=DOCS_NSDDATA,
        demo_status="listed",
        source="OpenAPI NSDDATA · API NSD",
        notes="Интерактивная демонстрация в MVP не подключена; доступен запрос тестового доступа и документация.",
    ),
    ServiceCatalogItem(
        id="disc-nsd",
        title="ДИСК НРД",
        group="Корпоративные данные",
        description="Просмотр данных НРД по компаниям, ценным бумагам и корпоративным действиям.",
        docs_url=NSDDATA_HOME,
        demo_status="external",
        source="nsddata.ru · продуктовый каталог",
        notes="Веб-сервис NSDDATA; отдельный интерактивный сценарий в витрине не требуется для MVP.",
    ),
    ServiceCatalogItem(
        id="getnews",
        title="Ленты новостей (GetNews)",
        group="Новости",
        description="Корпоративные и операционные новости НРД.",
        docs_url=DOCS_NSDDATA,
        demo_status="listed",
        source="OpenAPI NSDDATA · /api/get/news",
    ),
    ServiceCatalogItem(
        id="ttl",
        title="TTL — оценка ликвидности облигаций",
        group="Оценка и рынок",
        description="Оценка ликвидности облигаций (TTL).",
        docs_url=DOCS_NSDDATA,
        demo_status="listed",
        source="OpenAPI NSDDATA · /api/get/ttl",
    ),
    ServiceCatalogItem(
        id="rates",
        title="Индикативные ставки",
        group="Оценка и рынок",
        description="Агрегированная информация о значениях рыночных ставок на отчётную дату.",
        docs_url=DOCS_NSDDATA,
        demo_status="listed",
        source="OpenAPI NSDDATA · /api/get/rates",
    ),
    ServiceCatalogItem(
        id="assetholders",
        title="Доля нерезидентов в ОФЗ",
        group="Оценка и рынок",
        description="Данные по номиналу ОФЗ / структуре держателей.",
        docs_url=DOCS_NSDDATA,
        demo_status="listed",
        source="OpenAPI NSDDATA · /api/get/assetholders",
    ),
    ServiceCatalogItem(
        id="eod",
        title="EOD — итоги торгов зарубежных площадок",
        group="Оценка и рынок",
        description="Агрегированная информация об итогах торгов ценными бумагами с зарубежных площадок.",
        docs_url=DOCS_NSDDATA,
        demo_status="listed",
        source="OpenAPI NSDDATA · /api/get/eod",
    ),
    ServiceCatalogItem(
        id="otcmarket",
        title="Внебиржевой рынок (OTC)",
        group="Оценка и рынок",
        description="Средневзвешенная цена по внебиржевым сделкам внутри НРД.",
        docs_url=DOCS_NSDDATA,
        demo_status="listed",
        source="OpenAPI NSDDATA · /api/get/otcmarket",
    ),
    ServiceCatalogItem(
        id="repo",
        title="РЕПО с глобальными кредиторами",
        group="Оценка и рынок",
        description="Ценовые данные, корзины, рыночные цены и пороги переоценки по сделкам РЕПО.",
        docs_url=DOCS_NSDDATA,
        demo_status="listed",
        source="OpenAPI NSDDATA · /api/repo/*",
    ),
    ServiceCatalogItem(
        id="pif-structure",
        title="Структура активов ПИФ",
        group="Фонды",
        description="Состав активов фонда (подтверждённый метод API).",
        docs_url=DOCS_NSDDATA,
        demo_status="listed",
        source="OpenAPI NSDDATA · /api/v1/pif/fund-structure",
        notes="Метод подтверждён; отдельный UI-сценарий можно добавить после согласования демо-объектов.",
    ),
    ServiceCatalogItem(
        id="references",
        title="Справочники",
        group="Справочные сервисы",
        description="Справочники по ценным бумагам и связанным объектам обслуживания НРД.",
        docs_url=NSDDATA_HOME,
        demo_status="external",
        source="nsddata.ru · Reference Books",
    ),
    ServiceCatalogItem(
        id="additional-services",
        title="Дополнительные сервисы",
        group="Справочные сервисы",
        description="Официальные коммуникации, материалы выпусков и связанные сервисы NSDDATA.",
        docs_url=NSDDATA_HOME,
        demo_status="external",
        source="nsddata.ru · Additional Services",
    ),
]
