"""LEAKY PIPELINE 2 of 3. Something here uses information from the test rows while training.
Find it, explain it in one sentence, fix it, and rerun. Run from F3/:  python3 exercises/ml/leaky/leaky_2.py"""
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("data/house_clean.csv")
features = ["area_sqft", "bedrooms", "bathrooms", "age_years", "distance_to_city_km"]
X, y = df[features], df["price_lakh"]

# tidy up the numbers first: fill missing bathrooms, put every column on the same scale
X = SimpleImputer(strategy="median").fit_transform(X)
X = StandardScaler().fit_transform(X)

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
model = KNeighborsRegressor(n_neighbors=7).fit(X_tr, y_tr)
print(f"Test MAE: ₹{mean_absolute_error(y_te, model.predict(X_te)):.2f} lakh")
