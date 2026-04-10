def test_accounts_empty(client):
    r = client.get("/api/accounts")
    assert r.status_code == 200
    assert r.json() == []
