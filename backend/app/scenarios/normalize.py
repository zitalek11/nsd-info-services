from __future__ import annotations

from typing import Any


def normalize_view(scenario_id: str, raw: Any, params: dict[str, str]) -> dict[str, Any]:
    """Prepare UI-friendly view from adapter payload (live or mock)."""
    if scenario_id == "cki-financial-statements":
        if isinstance(raw, dict) and "indicators" in raw:
            return {
                "kind": "mixed",
                "title": raw.get("issuer", {}).get("name", "Финансовая отчётность"),
                "subtitle": f"Период: {params.get('period', raw.get('period', '—'))}",
                "table": {
                    "columns": [
                        {"key": "name", "label": "Показатель"},
                        {"key": "value", "label": "Значение"},
                        {"key": "unit", "label": "Ед. изм."},
                        {"key": "period", "label": "Период"},
                    ],
                    "rows": raw.get("indicators", []),
                },
                "chart": {
                    "title": "Выручка и чистая прибыль",
                    "series": raw.get("series", []),
                    "xKey": "period",
                    "lines": [
                        {"key": "revenue", "label": "Выручка"},
                        {"key": "net_profit", "label": "Чистая прибыль"},
                    ],
                },
            }
        return _generic(raw)

    if scenario_id == "cki-corporate-actions":
        items = raw.get("items", raw if isinstance(raw, list) else [])
        return {
            "kind": "table",
            "title": "Корпоративные действия (КД)",
            "table": {
                "columns": [
                    {"key": "event_type", "label": "Событие"},
                    {"key": "issuer", "label": "Эмитент"},
                    {"key": "security_name", "label": "Инструмент"},
                    {"key": "isin", "label": "ISIN"},
                    {"key": "record_date", "label": "Дата фиксации"},
                    {"key": "payment_date", "label": "Дата выплаты"},
                    {"key": "amount", "label": "Сумма"},
                    {"key": "currency", "label": "Валюта"},
                ],
                "rows": items,
            },
            "empty": len(items) == 0,
        }

    if scenario_id == "cki-payment-calendar":
        if isinstance(raw, dict):
            items = raw.get("data") or raw.get("items") or []
        elif isinstance(raw, list):
            items = raw
        else:
            items = []
        rows = []
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict):
                continue
            rows.append(
                {
                    "issuer": item.get("name_short_ru") or item.get("issuer"),
                    "security_name": item.get("security_name_full_ru") or item.get("security_name"),
                    "isin": item.get("isin"),
                    "period": item.get("period_name_short_ru") or item.get("period"),
                    "ex_dividend_date": item.get("ex_dividend_date_moex") or item.get("ex_dividend_date"),
                    "payment_date": item.get("nominee_payment_date") or item.get("payment_date"),
                    "dividend_amount": item.get("dividend_amount") or item.get("amount"),
                    "status": item.get("status_name_short_ru") or item.get("status"),
                }
            )
        rows.sort(key=lambda r: r.get("payment_date") or r.get("ex_dividend_date") or "")
        return {
            "kind": "table",
            "title": "Календарь выплат",
            "subtitle": "Дивидендный календарь по выбранному инструменту",
            "table": {
                "columns": [
                    {"key": "payment_date", "label": "Дата выплаты"},
                    {"key": "ex_dividend_date", "label": "Дата отсечки"},
                    {"key": "issuer", "label": "Эмитент"},
                    {"key": "security_name", "label": "Инструмент"},
                    {"key": "isin", "label": "ISIN"},
                    {"key": "period", "label": "Период"},
                    {"key": "dividend_amount", "label": "Дивиденд"},
                    {"key": "status", "label": "Статус"},
                ],
                "rows": rows,
            },
            "empty": len(rows) == 0,
        }

    if scenario_id == "cki-issuer-profile":
        company = raw.get("company") if isinstance(raw, dict) else raw
        if isinstance(company, list):
            company = company[0] if company else {}
        company_obj = raw.get("company", {}) if isinstance(raw, dict) else {}
        ratings = raw.get("ratings", []) if isinstance(raw, dict) else []
        cards = [
            {"label": "Краткое наименование", "value": company_obj.get("name_short_ru")},
            {"label": "Полное наименование", "value": company_obj.get("name_full_ru")},
            {"label": "ИНН", "value": company_obj.get("inn")},
            {"label": "ОГРН", "value": company_obj.get("ogrn")},
            {"label": "Тикер", "value": company_obj.get("secid")},
            {"label": "ID", "value": company_obj.get("basis_company_id")},
        ]
        return {
            "kind": "cards",
            "title": company_obj.get("name_short_ru") or "Профиль эмитента",
            "cards": cards,
            "table": {
                "columns": [
                    {"key": "agency_name_short_ru", "label": "Агентство"},
                    {"key": "rating_level_name_short_ru", "label": "Рейтинг"},
                    {"key": "rating_date", "label": "Дата"},
                    {"key": "forecast_name_short_ru", "label": "Прогноз"},
                ],
                "rows": ratings if isinstance(ratings, list) else [],
            },
        }

    if scenario_id == "cki-related-parties":
        affiliates = raw.get("affiliates", []) if isinstance(raw, dict) else raw
        return {
            "kind": "table",
            "title": f"Связанные лица · {raw.get('company', '') if isinstance(raw, dict) else ''}",
            "subtitle": f"Период: {raw.get('period', params.get('period', '—'))}" if isinstance(raw, dict) else None,
            "table": {
                "columns": [
                    {"key": "affiliate_name", "label": "Связанное лицо"},
                    {"key": "cause_type_name_short_ru", "label": "Тип связи"},
                    {"key": "capital_part", "label": "Доля капитала, %"},
                    {"key": "ordinary_share_part", "label": "Доля голосующих, %"},
                    {"key": "affiliate_inn", "label": "ИНН"},
                ],
                "rows": affiliates if isinstance(affiliates, list) else [],
            },
        }

    if scenario_id == "valuation-fair-value":
        val = raw.get("valuation", raw) if isinstance(raw, dict) else (raw[0] if isinstance(raw, list) and raw else {})
        if isinstance(val, list):
            val = val[0] if val else {}
        return {
            "kind": "cards",
            "title": val.get("name") or "Оценка инструмента",
            "cards": [
                {"label": "ISIN", "value": val.get("isin")},
                {"label": "Эмитент", "value": val.get("issuer")},
                {"label": "Дата оценки", "value": val.get("val_date") or val.get("est_date")},
                {"label": "Цена", "value": val.get("price")},
                {"label": "Цена, % номинала", "value": val.get("rate")},
                {"label": "Доходность", "value": val.get("yield")},
                {"label": "Валюта", "value": val.get("currency_code")},
                {"label": "Метод", "value": val.get("method_number")},
                {"label": "НКД", "value": val.get("acc_int")},
                {"label": "Номинал", "value": val.get("nominal")},
            ],
            "disclaimer": "Это оценка Ценового центра, а не биржевая котировка.",
        }

    if scenario_id == "valuation-history":
        points = raw.get("points") if isinstance(raw, dict) else raw
        if isinstance(raw, list):
            points = [
                {
                    "val_date": i.get("val_date") or i.get("est_date"),
                    "price": i.get("price"),
                    "yield": i.get("yield"),
                }
                for i in raw
            ]
        return {
            "kind": "chart",
            "title": f"История оценки · {params.get('isin', raw.get('isin') if isinstance(raw, dict) else '')}",
            "chart": {
                "title": "Оценочная цена",
                "series": points or [],
                "xKey": "val_date",
                "lines": [
                    {"key": "price", "label": "Цена"},
                    {"key": "yield", "label": "Доходность"},
                ],
            },
        }

    if scenario_id == "valuation-api-fields":
        fields = raw.get("fields") if isinstance(raw, dict) else None
        if fields is None and isinstance(raw, list) and raw and isinstance(raw[0], dict):
            fields = [{"name": k, "description": ""} for k in raw[0].keys()]
        return {
            "kind": "table",
            "title": "Поля результата оценки",
            "table": {
                "columns": [
                    {"key": "name", "label": "Поле"},
                    {"key": "description", "label": "Описание"},
                ],
                "rows": fields or [],
            },
        }

    if scenario_id == "pif-fund-card":
        fund = raw.get("fund", raw) if isinstance(raw, dict) else (raw[0] if isinstance(raw, list) and raw else {})
        if isinstance(fund, list):
            fund = fund[0] if fund else {}
        return {
            "kind": "cards",
            "title": fund.get("fund_name_short") or "Карточка фонда",
            "cards": [
                {"label": "Полное название", "value": fund.get("fund_name_full")},
                {"label": "УК", "value": fund.get("company_name")},
                {"label": "ISIN", "value": fund.get("isin")},
                {"label": "Код НРД", "value": fund.get("code_nsd")},
                {"label": "Рег. номер", "value": fund.get("reg_number")},
                {"label": "Тип", "value": fund.get("fund_type")},
                {"label": "Категория", "value": fund.get("fund_category")},
                {"label": "Статус", "value": fund.get("fund_state")},
                {"label": "Тикер", "value": fund.get("ticker_moex")},
                {"label": "Депозитарий", "value": fund.get("depository")},
            ],
        }

    if scenario_id == "pif-quotes":
        latest = raw.get("latest") if isinstance(raw, dict) else (raw[0] if isinstance(raw, list) and raw else {})
        history = raw.get("history") if isinstance(raw, dict) else raw
        if isinstance(raw, list):
            latest = raw[0] if raw else {}
        return {
            "kind": "mixed",
            "title": latest.get("fund_name_short") or "Стоимость пая и СЧА",
            "cards": [
                {"label": "Дата", "value": latest.get("quote_date")},
                {"label": "Стоимость пая", "value": latest.get("unit_price")},
                {"label": "СЧА", "value": latest.get("net_asset_value")},
                {"label": "Число паёв", "value": latest.get("units_amount")},
                {"label": "Валюта", "value": latest.get("currency")},
                {"label": "ISIN", "value": latest.get("isin")},
            ],
            "chart": {
                "title": "История стоимости пая",
                "series": history if isinstance(history, list) else [],
                "xKey": "quote_date",
                "lines": [
                    {"key": "unit_price", "label": "Стоимость пая"},
                    {"key": "net_asset_value", "label": "СЧА"},
                ],
            },
        }

    return _generic(raw)


def _generic(raw: Any) -> dict[str, Any]:
    if isinstance(raw, list):
        rows = raw[:50]
        cols = sorted({k for row in rows if isinstance(row, dict) for k in row.keys()})[:12]
        return {
            "kind": "table",
            "title": "Результат",
            "table": {
                "columns": [{"key": c, "label": c} for c in cols],
                "rows": rows,
            },
            "empty": len(rows) == 0,
        }
    if isinstance(raw, dict):
        return {
            "kind": "cards",
            "title": "Результат",
            "cards": [
                {"label": str(k), "value": v}
                for k, v in list(raw.items())[:20]
                if not str(k).startswith("_")
            ],
        }
    return {"kind": "cards", "title": "Результат", "cards": [{"label": "Значение", "value": str(raw)}]}
