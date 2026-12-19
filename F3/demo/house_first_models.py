"""F3.16 demo: baseline → linear regression → decision tree on Kochi house prices. MAE in ₹ lakh.
Run from F3/:  python3 demo/house_first_models.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor
from house_ml import load, model_pipeline

X, y = load()
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"Rows: {len(X)} | train {len(X_train)} | test {len(X_test)}")

# Step 1: the baseline. "Always guess the median price" — any real model must beat this.
base = DummyRegressor(strategy="median").fit(X_train, y_train)
print(f"Baseline guess: ₹{base.predict(X_test[:1])[0]:.1f} lakh for every house")

# Step 2: linear regression on one number column, so the coefficient is easy to read
lr1 = LinearRegression().fit(X_train[["area_sqft"]], y_train)
print(f"Each extra sq ft adds about ₹{lr1.coef_[0] * 100000:,.0f}  (intercept {lr1.intercept_:.1f} lakh)")

# Step 3: full pipelines (fill missing, scale, one-hot locality) for three models
models = {
    "Baseline (median)": DummyRegressor(strategy="median"),
    "Linear regression": model_pipeline(LinearRegression()),
    "Decision tree (no limit)": model_pipeline(DecisionTreeRegressor(random_state=42)),
    "Decision tree (depth 5)": model_pipeline(DecisionTreeRegressor(max_depth=5, random_state=42)),
}
rows = []
for name, m in models.items():
    m.fit(X_train, y_train)
    rows.append((name, mean_absolute_error(y_train, m.predict(X_train)), mean_absolute_error(y_test, m.predict(X_test))))
print()
print(f"{'Model':<26}{'Train MAE':>10}{'Test MAE':>10}")
for name, tr, te in rows:
    print(f"{name:<26}{tr:>10.1f}{te:>10.1f}")
print("(MAE = average miss, in ₹ lakh. Lower is better.)")
