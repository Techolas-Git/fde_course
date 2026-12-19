# F2.06 · testing without starting a server.  Run:  pytest -q test_crud_items.py
from fastapi.testclient import TestClient
from crud_items import app

client = TestClient(app)


def test_create_returns_201():
    r = client.post("/snacks", json={"name": "Pazham pori", "price": 15})
    assert r.status_code == 201
    assert r.json()["name"] == "Pazham pori"


def test_missing_snack_is_404():
    r = client.get("/snacks/999")
    assert r.status_code == 404


def test_bad_price_is_422():
    r = client.post("/snacks", json={"name": "Unniyappam", "price": -5})
    assert r.status_code == 422
