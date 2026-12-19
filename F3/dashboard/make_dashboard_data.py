"""F3.24 demo, step 3: the data behind the house price dashboard.
Writes two CSV files for Power BI / Tableau (the F3.09 tool):
  house_predictions.csv  every test house: actual vs predicted price, and the miss
  locality_trends.csv    median price per locality per quarter (listing date)
and dashboard_preview.png, a sketch of the 2 main visuals made with matplotlib."""
import sys, pathlib, warnings
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
warnings.filterwarnings("ignore")
import joblib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common.house_data import DATA, NUMERIC, CATEGORICAL, TARGET, split

df = pd.read_csv(DATA)
X, y = df[NUMERIC + CATEGORICAL], df[TARGET]
_, X_test, _, y_test = split(X, y)
model = joblib.load(HERE.parent / "house_api" / "house_model.joblib")
test = df.loc[X_test.index, ["house_id", "locality", "area_sqft", "bedrooms"]].copy()
test["actual_lakh"] = y_test.values
test["predicted_lakh"] = model.predict(X_test).round(1)
test["miss_lakh"] = (test["predicted_lakh"] - test["actual_lakh"]).round(1)
test.to_csv(HERE / "house_predictions.csv", index=False)

df["quarter"] = pd.PeriodIndex(pd.to_datetime(df["listed_date"]), freq="Q").astype(str)
trends = df.groupby(["locality", "quarter"])[TARGET].agg(median_price_lakh="median", listings="count").reset_index()
trends["median_price_lakh"] = trends["median_price_lakh"].round(1)
trends.to_csv(HERE / "locality_trends.csv", index=False)

print(f"house_predictions.csv: {len(test)} test houses")
print(f"locality_trends.csv:   {len(trends)} rows ({trends.locality.nunique()} localities x {trends.quarter.nunique()} quarters)")
print("\nmedian price by locality (all listings, ₹ lakh):")
print(df.groupby("locality")[TARGET].median().sort_values(ascending=False).round(1).to_string())
print(f"\nwithin ±₹10 lakh: {(test.miss_lakh.abs() <= 10).mean() * 100:.0f}% of test houses")
print("biggest under-estimate:", test.sort_values("miss_lakh").iloc[0][["house_id", "locality", "actual_lakh", "predicted_lakh"]].to_dict())

fig, ax = plt.subplots(1, 2, figsize=(13, 5))
med = df.groupby("locality")[TARGET].median().sort_values()
ax[0].barh(med.index, med.values, color="#0D9488")
ax[0].set_title("Median price by locality (₹ lakh)")
ax[1].scatter(test.actual_lakh, test.predicted_lakh, s=18, color="#4F46E5")
lim = [0, max(test.actual_lakh.max(), test.predicted_lakh.max()) + 10]
ax[1].plot(lim, lim, "--", color="#94A3B8")
ax[1].set_xlabel("actual (₹ lakh)"); ax[1].set_ylabel("predicted (₹ lakh)")
ax[1].set_title("Predicted vs actual, 96 test houses")
plt.tight_layout(); plt.savefig(HERE / "dashboard_preview.png", dpi=110)
print("\nsaved dashboard_preview.png")
