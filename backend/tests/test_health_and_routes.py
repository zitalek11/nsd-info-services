def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "cki" in data["products"]


def test_products(client):
    r = client.get("/api/products")
    assert r.status_code == 200
    titles = [p["title"] for p in r.json()]
    assert "Центр корпоративной информации" in titles
    assert "Ценовой центр" in titles
    assert "Агрегатор ПИФ" in titles


def test_scenarios_registry(client):
    r = client.get("/api/scenarios")
    assert r.status_code == 200
    ids = {s["id"] for s in r.json()}
    assert "cki-financial-statements" in ids
    assert "valuation-fair-value" in ids
    assert "pif-quotes" in ids
