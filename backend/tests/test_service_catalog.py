def test_service_catalog_covers_core_and_extra(client):
    r = client.get("/api/service-catalog")
    assert r.status_code == 200
    items = r.json()
    ids = {i["id"] for i in items}
    # interactive focus products
    assert "cki" in ids
    assert "valuation-center" in ids
    assert "pif-aggregator" in ids
    # other client services visible in catalog
    for required in [
        "api-nsd",
        "disc-nsd",
        "getnews",
        "ttl",
        "rates",
        "assetholders",
        "eod",
        "otcmarket",
        "repo",
        "pif-structure",
        "references",
        "additional-services",
    ]:
        assert required in ids, required
    interactive = [i for i in items if i["demo_status"] == "interactive"]
    assert len(interactive) == 3


def test_all_scenarios_run_successfully(client):
    scenarios = client.get("/api/scenarios").json()
    assert len(scenarios) >= 10
    defaults = {
        "cki-financial-statements": {
            "issuer": "DEMOA",
            "period": "2024Y",
            "accounting_type": "msfo",
        },
        "cki-corporate-actions": {"security": "RU000DEMO001"},
        "cki-payment-calendar": {"security": "RU000DEMO001"},
        "cki-issuer-profile": {"issuer": "DEMOA"},
        "cki-related-parties": {"issuer": "DEMOA", "period": "2024Y"},
        "valuation-fair-value": {"isin": "RU000DEMO002"},
        "valuation-history": {"isin": "RU000DEMO002"},
        "valuation-api-fields": {"isin": "RU000DEMO002"},
        "pif-fund-card": {"fund": "RU000DEMOP01"},
        "pif-quotes": {"fund": "RU000DEMOP01"},
    }
    for s in scenarios:
        params = defaults[s["id"]]
        r = client.post(f"/api/scenarios/{s['id']}/run", json={"params": params})
        assert r.status_code == 200, s["id"]
        data = r.json()
        assert data["status"] == "READY", s["id"]
        assert data["source_mode"] == "MOCK"
        assert data["api_view"]["path"]
        assert data["view"]
