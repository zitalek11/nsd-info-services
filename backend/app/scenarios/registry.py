from __future__ import annotations

from ..models.common import (
    ApiContractInfo,
    ProductId,
    ProductInfo,
    ScenarioMeta,
    ScenarioParam,
    ScenarioParamOption,
    ScenarioStatus,
)

DOCS_CKI = "https://iss.moex.com/iss/apps/nsd_corp_info/v1/docs#/"
DOCS_NSDDATA = "https://nsddata.ru/ru/products/api/docs#/"
DOCS_PIF = "https://nsddata.ru/ru/products/api/docs#/PIF/get_api_v1_pif_fund_quotes"

PRODUCTS: list[ProductInfo] = [
    ProductInfo(
        id=ProductId.CKI,
        title="Центр корпоративной информации",
        short="Корпоративные и финансовые данные об эмитентах и инструментах: КД, календарь выплат, отчётность.",
        for_whom=["Аналитики", "Риск-менеджеры", "Операционные подразделения", "IT-интеграторы"],
        tasks=[
            "Посмотреть корпоративные действия (КД) по инструменту",
            "Открыть календарь выплат (дивиденды)",
            "Посмотреть показатели финансовой отчётности эмитента",
            "Получить профиль эмитента и рейтинги",
            "Изучить связанные лица по отчётности",
        ],
        examples=[
            "корпоративные действия (КД)",
            "календарь выплат",
            "МСФО",
            "РСБУ",
            "рейтинги",
            "связанные лица",
            "профиль эмитента",
        ],
        docs_url=DOCS_CKI,
        route="/cki",
    ),
    ProductInfo(
        id=ProductId.VALUATION,
        title="Ценовой центр",
        short="Оценочные данные о финансовых инструментах от уполномоченного источника.",
        for_whom=["Оценщики", "Риск-менеджеры", "Бухгалтерия и МСФО", "Казначейство"],
        tasks=[
            "Посмотреть оценочную стоимость инструмента",
            "Посмотреть историю оценок",
            "Понять, какие поля возвращает API оценки",
        ],
        examples=["оценочная стоимость", "история значений", "параметры оценки"],
        docs_url=DOCS_NSDDATA,
        route="/valuation",
    ),
    ProductInfo(
        id=ProductId.PIF,
        title="Агрегатор ПИФ",
        short="Данные о паевых инвестиционных фондах: карточка фонда, стоимость пая и СЧА.",
        for_whom=["УК и банки", "Аналитики фондов", "Платформы дистрибуции"],
        tasks=[
            "Посмотреть карточку фонда",
            "Посмотреть стоимость пая и СЧА",
        ],
        examples=["сведения о фонде", "стоимость пая", "СЧА", "котировки"],
        docs_url=DOCS_PIF,
        route="/pif",
    ),
]

_ISSUERS = [
    ScenarioParamOption(value="DEMOA", label="АО «Северная Заря» (демо)"),
    ScenarioParamOption(value="DEMOB", label="ООО «Восток-Финанс» (демо)"),
]
_PERIODS = [
    ScenarioParamOption(value="2024Y", label="2024 год"),
    ScenarioParamOption(value="2023Y", label="2023 год"),
    ScenarioParamOption(value="2024Y2Q", label="2 кв. 2024"),
]
_SECURITIES = [
    ScenarioParamOption(value="RU000DEMO001", label="Акции DEMOA · RU000DEMO001"),
    ScenarioParamOption(value="RU000DEMO002", label="Облигация DEMO-BOND-01 · RU000DEMO002"),
]
_ISINS = [
    ScenarioParamOption(value="RU000DEMO002", label="RU000DEMO002 · DEMO-BOND-01"),
]
_FUNDS = [
    ScenarioParamOption(value="RU000DEMOP01", label="Демо-фонд «Баланс» · RU000DEMOP01"),
]

SCENARIOS: list[ScenarioMeta] = [
    ScenarioMeta(
        id="cki-financial-statements",
        product=ProductId.CKI,
        route="/cki/financial-statements",
        title="Финансовая отчётность",
        business_task="Нужно быстро понять ключевые показатели компании",
        description="Выберите эмитента и период, чтобы увидеть показатели отчётности в табличном виде.",
        value_what="Показатели финансовой отчётности по выбранному эмитенту и периоду.",
        value_why="Финансовые данные можно использовать для анализа компании без ручного сбора множества отдельных отчётов.",
        value_for_systems="Система клиента может получать нормализованные показатели через API ЦКИ.",
        status=ScenarioStatus.READY,
        params=[
            ScenarioParam(name="issuer", label="Эмитент", options=_ISSUERS),
            ScenarioParam(name="period", label="Период", options=_PERIODS),
            ScenarioParam(
                name="accounting_type",
                label="Тип отчётности",
                options=[
                    ScenarioParamOption(value="msfo", label="МСФО"),
                    ScenarioParamOption(value="rsbu", label="РСБУ"),
                ],
            ),
        ],
        api=ApiContractInfo(
            path="/accounting/{accounting_type}/reports",
            docs_url=DOCS_CKI,
            confirmation_status="CONFIRMED",
            auth="по контракту ЦКИ / демо-контуру",
        ),
        visual="mixed",
    ),
    ScenarioMeta(
        id="cki-corporate-actions",
        product=ProductId.CKI,
        route="/cki/corporate-actions",
        title="Корпоративные действия",
        business_task="Нужно увидеть выплату по инструменту",
        description="Посмотрите информацию о дивидендной или купонной выплате: инструмент, дата, сумма и другие параметры.",
        value_what="Событие, эмитент, инструмент, даты и параметры выплаты.",
        value_why="Такие данные можно использовать для контроля событий по инструментам и интеграции в операционные системы.",
        value_for_systems="Клиентская система может подписываться на КД через API без ручного разбора сообщений.",
        status=ScenarioStatus.READY,
        params=[ScenarioParam(name="security", label="Инструмент", options=_SECURITIES)],
        api=ApiContractInfo(
            path="/corp-actions-new/dividends",
            docs_url=DOCS_CKI,
            confirmation_status="CONFIRMED",
            auth="по контракту ЦКИ / демо-контуру",
            notes="Для купонов подтверждён соседний метод /corp-actions-new/coupons",
        ),
        visual="table",
    ),
    ScenarioMeta(
        id="cki-issuer-profile",
        product=ProductId.CKI,
        route="/cki/issuer-profile",
        title="Профиль эмитента",
        business_task="Нужна карточка эмитента с идентификаторами",
        description="Название, идентификаторы и рейтинги эмитента — в одном месте.",
        value_what="Идентификаторы, наименование, базовые атрибуты и рейтинги (если доступны).",
        value_why="Единый профиль помогает согласовать справочники клиента с данными НРД.",
        value_for_systems="Можно обогащать карточку контрагента через /info/companies-extended и /rating/companies.",
        status=ScenarioStatus.READY,
        params=[ScenarioParam(name="issuer", label="Эмитент", options=_ISSUERS)],
        api=ApiContractInfo(
            path="/info/companies-extended",
            docs_url=DOCS_CKI,
            confirmation_status="CONFIRMED",
            auth="по контракту ЦКИ / демо-контуру",
        ),
        visual="cards",
    ),
    ScenarioMeta(
        id="cki-related-parties",
        product=ProductId.CKI,
        route="/cki/related-parties",
        title="Связанные лица",
        business_task="Нужно понять круг связанных организаций и лиц",
        description="Кто связан с компанией: организации, лица, тип связи и доли.",
        value_what="Связанные организации/лица, тип связи, доли участия (если есть).",
        value_why="Полезно для комплаенса и анализа структуры группы без ручного сбора списков.",
        value_for_systems="Интеграция через /reporting/affiliates/reports и /reporting/group-related-data.",
        status=ScenarioStatus.READY,
        params=[
            ScenarioParam(name="issuer", label="Эмитент", options=_ISSUERS),
            ScenarioParam(name="period", label="Период", options=_PERIODS),
        ],
        api=ApiContractInfo(
            path="/reporting/affiliates/reports",
            docs_url=DOCS_CKI,
            confirmation_status="CONFIRMED",
            auth="по контракту ЦКИ / демо-контуру",
        ),
        visual="table",
    ),
    ScenarioMeta(
        id="valuation-fair-value",
        product=ProductId.VALUATION,
        route="/valuation/fair-value",
        title="Оценка инструмента",
        business_task="Нужна оценочная стоимость по ISIN",
        description="Посмотрите доступную оценку инструмента Ценового центра: дата, цена, доходность и метод.",
        value_what="Оценочная стоимость и связанные параметры на дату оценки.",
        value_why="Оценка от уполномоченного источника нужна для учёта, риска и отчётности.",
        value_for_systems="Система клиента получает справедливую стоимость через /api/get/valuationnew.",
        status=ScenarioStatus.READY,
        params=[ScenarioParam(name="isin", label="ISIN", options=_ISINS)],
        api=ApiContractInfo(
            path="/api/get/valuationnew",
            docs_url=DOCS_NSDDATA,
            confirmation_status="CONFIRMED",
            auth="Bearer (login → access_token)",
        ),
        visual="cards",
    ),
    ScenarioMeta(
        id="valuation-history",
        product=ProductId.VALUATION,
        route="/valuation/history",
        title="История оценки",
        business_task="Нужно увидеть динамику оценочной стоимости",
        description="Как менялась оценка инструмента со временем.",
        value_what="Временной ряд оценочной стоимости.",
        value_why="История помогает объяснить изменение оценки без самостоятельного расчёта.",
        value_for_systems="Тот же метод /api/get/valuationnew с фильтром по датам.",
        status=ScenarioStatus.READY,
        params=[ScenarioParam(name="isin", label="ISIN", options=_ISINS)],
        api=ApiContractInfo(
            path="/api/get/valuationnew",
            docs_url=DOCS_NSDDATA,
            confirmation_status="CONFIRMED",
            auth="Bearer (login → access_token)",
        ),
        visual="chart",
    ),
    ScenarioMeta(
        id="valuation-api-fields",
        product=ProductId.VALUATION,
        route="/valuation/api-fields",
        title="Параметры оценки в API",
        business_task="Нужно понять, какие поля приходят из Ценового центра",
        description="Какие поля приходят в ответе оценки — полезно перед интеграцией.",
        value_what="Состав полей ответа оценки (базовые и дополнительные).",
        value_why="Помогает заранее спроектировать интеграцию и модель данных клиента.",
        value_for_systems="Базовый метод /api/get/valuationnew и расширенный /api/get/valuationnewadd.",
        status=ScenarioStatus.READY,
        params=[ScenarioParam(name="isin", label="ISIN", options=_ISINS)],
        api=ApiContractInfo(
            path="/api/get/valuationnewadd",
            docs_url=DOCS_NSDDATA,
            confirmation_status="CONFIRMED",
            auth="Bearer (login → access_token)",
        ),
        visual="table",
    ),
    ScenarioMeta(
        id="pif-fund-card",
        product=ProductId.PIF,
        route="/pif/fund-card",
        title="Карточка фонда",
        business_task="Нужны основные сведения о ПИФ",
        description="Название, управляющая компания, идентификаторы и доступные характеристики фонда.",
        value_what="Карточка паевого фонда.",
        value_why="Быстрое знакомство со справочными данными фонда без ручного поиска по сайтам УК.",
        value_for_systems="Метод /api/v1/pif/funds.",
        status=ScenarioStatus.READY,
        params=[ScenarioParam(name="fund", label="Фонд", options=_FUNDS)],
        api=ApiContractInfo(
            path="/api/v1/pif/funds",
            docs_url=DOCS_PIF,
            confirmation_status="CONFIRMED",
            auth="Bearer (login → access_token)",
        ),
        visual="cards",
    ),
    ScenarioMeta(
        id="pif-quotes",
        product=ProductId.PIF,
        route="/pif/quotes",
        title="Стоимость пая и СЧА",
        business_task="Нужна стоимость пая и СЧА на дату",
        description="Стоимость пая, СЧА и история значений по фонду.",
        value_what="Котировки пая и стоимость чистых активов.",
        value_why="Данные полезны для мониторинга фондов и витрин дистрибуции.",
        value_for_systems="Метод /api/v1/pif/fund-quotes.",
        status=ScenarioStatus.READY,
        params=[ScenarioParam(name="fund", label="Фонд", options=_FUNDS)],
        api=ApiContractInfo(
            path="/api/v1/pif/fund-quotes",
            docs_url=DOCS_PIF,
            confirmation_status="CONFIRMED",
            auth="Bearer (login → access_token)",
        ),
        visual="mixed",
    ),
]

SCENARIO_BY_ID = {s.id: s for s in SCENARIOS}
SCENARIO_BY_ROUTE = {s.route: s for s in SCENARIOS}
PRODUCT_BY_ID = {p.id: p for p in PRODUCTS}
