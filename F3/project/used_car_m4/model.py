"""Load the saved model ONCE (at import), then predict from a plain dict.
Ask Antigravity / Gemini Code Assist to help, then explain every line in your AI_USE_LOG.md."""
import json, pathlib
import joblib, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent
MODEL = joblib.load(HERE / "used_car_model.joblib")      # loaded once, at start-up. Never inside predict_price!
INFO = json.loads((HERE / "model_info.json").read_text())
CURRENT_YEAR = 2026


def predict_price(car: dict) -> dict:
    # TODO 1: the model was trained on car_age, not year. Add car_age = CURRENT_YEAR - car["year"].
    # TODO 2: build a one-row DataFrame and call MODEL.predict.
    # TODO 3: return price_lakh, price_rupees and a typical range (± INFO["test_mae_lakh"]).
    raise NotImplementedError
