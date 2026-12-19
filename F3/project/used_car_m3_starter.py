"""Used-car price predictor — milestone 3 (STARTER). Due at the end of F3.19.
Use YOUR clean data from milestone 2 (clean/...). data/used_cars_clean.csv is a stand-in with the same columns.
Run:  python3 project/used_car_m3_starter.py"""
import sys
sys.path.insert(0, ".")          # run from F3/ so common/ imports work
import pandas as pd
from sklearn.model_selection import KFold, train_test_split

df = pd.read_csv("data/used_cars_clean.csv")
NUM = ["car_age", "km_driven"]
CAT = ["brand", "model", "fuel", "transmission", "owner", "city"]
X, y = df[NUM + CAT], df["price_lakh"]
X_dev, X_test, y_dev, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
cv = KFold(5, shuffle=True, random_state=42)

# 1. TODO: a ColumnTransformer (impute + scale numbers, one-hot categories) inside each Pipeline
# 2. TODO: baseline (DummyRegressor median), LinearRegression, XGBoost (common.boost.make_booster) → 5-fold CV MAE in ₹
# 3. TODO: fill templates/MODEL_COMPARISON.md with the results
# 4. TODO: fit the winner on X_dev, score X_test ONCE
# 5. TODO: error analysis: which brands / ages / fuels are predicted worst? Write 3 sentences the dealer would understand
# 6. TODO: joblib.dump(model, "used_car_model.joblib")
