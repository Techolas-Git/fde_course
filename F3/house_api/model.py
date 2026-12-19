"""Loads the saved model ONCE, when this module is first imported, and predicts from a plain dict.
Keeping this separate from app.py means you can test the prediction without a web server."""
import json, pathlib
import joblib
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
MODEL = joblib.load(HERE / "house_model.joblib")          # loaded once, reused for every request
INFO = json.loads((HERE / "model_info.json").read_text())
COLUMNS = ["area_sqft", "bedrooms", "bathrooms", "age_years", "distance_to_city_km", "locality", "furnishing"]


def predict_price(house: dict) -> dict:
    row = pd.DataFrame([{c: house[c] for c in COLUMNS}])
    price = float(MODEL.predict(row)[0])
    miss = INFO["test_mae_lakh"]
    return {
        "price_lakh": round(price, 1),
        "typical_range_lakh": [round(max(price - miss, 0), 1), round(price + miss, 1)],
        "note": f"On houses it had not seen, the model missed by ₹{miss} lakh on average.",
        "model": INFO["model"],
    }
