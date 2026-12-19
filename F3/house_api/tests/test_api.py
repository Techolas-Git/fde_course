"""Run from house_api/:  python3 -m pytest -q"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
import model
from app import app

client = TestClient(app)
GOOD = {"area_sqft": 1500, "bedrooms": 3, "bathrooms": 2, "age_years": 5,
        "distance_to_city_km": 8, "locality": "Kakkanad", "furnishing": "Semi-furnished"}


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_predict_returns_a_sensible_price():
    r = client.post("/predict", json=GOOD)
    assert r.status_code == 200
    body = r.json()
    assert 20 < body["price_lakh"] < 600
    low, high = body["typical_range_lakh"]
    assert low < body["price_lakh"] < high


def test_bigger_house_costs_more():
    small = client.post("/predict", json={**GOOD, "area_sqft": 900}).json()["price_lakh"]
    big = client.post("/predict", json={**GOOD, "area_sqft": 2500}).json()["price_lakh"]
    assert big > small


def test_bad_input_is_rejected():
    r = client.post("/predict", json={**GOOD, "area_sqft": -5})
    assert r.status_code == 422
    r = client.post("/predict", json={**GOOD, "locality": "Mumbai"})
    assert r.status_code == 422


def test_model_is_loaded_once():
    before = id(model.MODEL)
    client.post("/predict", json=GOOD)
    client.post("/predict", json=GOOD)
    assert id(model.MODEL) == before
