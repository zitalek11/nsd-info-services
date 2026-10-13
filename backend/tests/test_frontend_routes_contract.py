"""Контракт прямых ссылок сценариев — должен совпадать с frontend router."""

EXPECTED_ROUTES = {
    "/cki/financial-statements",
    "/cki/corporate-actions",
    "/cki/payment-calendar",
    "/cki/issuer-profile",
    "/cki/related-parties",
    "/valuation/fair-value",
    "/valuation/history",
    "/valuation/api-fields",
    "/pif/fund-card",
    "/pif/quotes",
}


def test_scenario_routes_match_frontend_contract(client):
    routes = {s["route"] for s in client.get("/api/scenarios").json()}
    assert routes == EXPECTED_ROUTES
