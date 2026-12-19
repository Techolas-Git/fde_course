import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
SWIFT = {"brand": "Maruti", "model": "Swift", "year": 2019, "km_driven": 45000, "fuel": "Petrol",
         "transmission": "Manual", "owner": "First", "city": "Kochi"}


def test_predict_ok():
    r = client.post("/predict", json=SWIFT)
    assert r.status_code == 200 and 1 < r.json()["price_lakh"] < 15

# TODO: at least 2 more tests, e.g. an older car is cheaper; a bad year gets 422; an unknown brand gets 400.
