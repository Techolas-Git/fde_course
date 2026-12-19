"""LEAKY PIPELINE 1 of 3. Something here makes the score look far better than it will be for real.
Find it, explain it in one sentence, fix it, and rerun. Run from F3/:  python3 exercises/ml/leaky/leaky_1.py"""
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/house_clean.csv")
# the agent added this column from the broker's final sale sheet
df["price_per_sqft"] = df["price_lakh"] * 100000 / df["area_sqft"]

features = ["area_sqft", "bedrooms", "age_years", "distance_to_city_km", "price_per_sqft"]
X, y = df[features], df["price_lakh"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
model = RandomForestRegressor(n_estimators=200, random_state=42).fit(X_tr, y_tr)
print(f"Test MAE: ₹{mean_absolute_error(y_te, model.predict(X_te)):.1f} lakh")
