"""House price predictor: the F3.01–F3.04 statistics step (instructor demo).
F3.01: a house is a vector, the dataset is a matrix.
F3.03: describe the prices (mean vs median, spread, outliers, correlation).
F3.04: agree the success metric (MAE in ₹ lakh) and score a first guess.
Run from the F3 folder:  python3 demo/house_demo_stats.py
The data is synthetic (invented for teaching)."""
import numpy as np
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "kochi_houses.csv"
X = np.loadtxt(DATA, delimiter=",", skiprows=1, usecols=(2, 3, 4, 5))
price = np.loadtxt(DATA, delimiter=",", skiprows=1, usecols=6)

print("== F3.01: vectors and matrices ==")
print("one house (vector):", X[0])
print("dataset (matrix) shape:", X.shape, "-> rows = houses, columns = features")

print("\n== F3.03: describe the prices ==")
print(f"mean {price.mean():.1f} lakh | median {np.median(price):.1f} lakh | std {price.std():.1f} lakh")
q1, q3 = np.percentile(price, [25, 75]); fence = q3 + 1.5 * (q3 - q1)
print(f"outliers above {fence:.1f} lakh:", price[price > fence])
print(f"corr(area, price) = {np.corrcoef(X[:, 0], price)[0, 1]:.2f}")

print("\n== F3.04: success metric ==")
weights = np.array([0.05, 2, -0.5, -1.0])   # a first guess, not trained (F3.16 learns real weights)
err = X @ weights - price
print(f"MAE  {np.abs(err).mean():.1f} lakh  <- 'on average we're off by this much'")
print(f"RMSE {np.sqrt((err ** 2).mean()):.1f} lakh  <- bigger, because the luxury homes are missed badly")
normal = price <= fence
print(f"MAE without the 3 luxury homes: {np.abs(err[normal]).mean():.1f} lakh")
