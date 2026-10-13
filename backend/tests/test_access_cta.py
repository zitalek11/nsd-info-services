def test_access_request(client):
    r = client.get("/api/access-request", params={"product": "cki"})
    assert r.status_code == 200
    data = r.json()
    assert data["configured"] is True
    assert "nsddata.ru" in (data["url"] or "")
    assert "cki" in data["message"]
