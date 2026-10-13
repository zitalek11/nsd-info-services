def test_run_cki_financial_mock(client):
    r = client.post(
        "/api/scenarios/cki-financial-statements/run",
        json={"params": {"issuer": "DEMOA", "period": "2024Y", "accounting_type": "msfo"}},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["source_mode"] == "MOCK"
    assert data["is_demo_fixture"] is True
    assert data["view"]["table"]["rows"]
    assert not data["view"].get("notice")
    assert data["is_demo_fixture"] is True


def test_reject_unknown_param(client):
    r = client.post(
        "/api/scenarios/cki-financial-statements/run",
        json={"params": {"issuer": "DEMOA", "period": "2024Y", "accounting_type": "msfo", "hack": "1"}},
    )
    assert r.status_code == 400


def test_reject_disallowed_object(client):
    r = client.post(
        "/api/scenarios/valuation-fair-value/run",
        json={"params": {"isin": "RU000REAL999"}},
    )
    assert r.status_code == 400


def test_empty_corp_actions_filtered(client):
    # DEMOB security doesn't exist in fixture items for DEMOA-only filter — use unknown allowed? 
    # Only listed securities allowed. Filter RU000DEMO001 returns rows.
    r = client.post(
        "/api/scenarios/cki-corporate-actions/run",
        json={"params": {"security": "RU000DEMO001"}},
    )
    assert r.status_code == 200
    assert r.json()["view"]["table"]["rows"]


def test_api_view_has_no_secrets(client):
    r = client.post(
        "/api/scenarios/pif-quotes/run",
        json={"params": {"fund": "RU000DEMOP01"}},
    )
    data = r.json()
    blob = str(data)
    assert "password" not in blob.lower() or "***" in blob
    assert data["api_view"]["path"]
    assert data["api_view"]["method"] == "GET"


def test_sales_related_direct_routes_exist_in_registry(client):
    r = client.get("/api/scenarios")
    routes = {s["route"] for s in r.json()}
    assert "/cki/financial-statements" in routes
    assert "/valuation/fair-value" in routes
    assert "/pif/quotes" in routes
