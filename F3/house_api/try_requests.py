"""Calls /predict three times and prints the answers. Start the server first: uvicorn app:app"""
import json
from fastapi.testclient import TestClient   # in class you can also use: curl or http://127.0.0.1:8000/docs
from app import app

client = TestClient(app)
houses = [
    {"area_sqft": 1500, "bedrooms": 3, "bathrooms": 2, "age_years": 5, "distance_to_city_km": 8, "locality": "Kakkanad", "furnishing": "Semi-furnished"},
    {"area_sqft": 2200, "bedrooms": 4, "bathrooms": 4, "age_years": 2, "distance_to_city_km": 3, "locality": "Panampilly Nagar", "furnishing": "Furnished"},
    {"area_sqft": 1500, "bedrooms": 3, "bathrooms": 2, "age_years": 5, "distance_to_city_km": 8, "locality": "Mumbai"},
]
for h in houses:
    r = client.post("/predict", json=h)
    b = r.json()
    if r.status_code == 200:
        print(r.status_code, h["locality"], f"-> ₹{b['price_lakh']} lakh, typical range {b['typical_range_lakh']}")
    else:
        print(r.status_code, h["locality"], "->", b["detail"][0]["loc"], b["detail"][0]["type"])
