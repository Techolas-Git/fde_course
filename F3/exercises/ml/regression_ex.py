"""F3.16–F3.20 · Regression exercises R1–R4 (starter). Data: data/kochi_rent.csv (rent in ₹ per month).
Run from F3/:  python3 exercises/ml/regression_ex.py   — fill in every TODO."""
import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/kochi_rent.csv")
NUM, CAT = ["area_sqft", "bhk", "floor"], ["locality", "furnishing"]
X, y = df[NUM + CAT], df["rent_inr"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)

# R1 (F3.16, in class): baseline vs linear regression on the 3 number columns. Print both test MAEs in ₹.
# TODO: DummyRegressor(strategy="median") and LinearRegression() on X_tr[NUM]

# R2 (F3.16, in class): print each coefficient of the R1 linear regression and write one plain sentence for each.
# TODO: zip(NUM, lr.coef_)

# R3 (F3.16, homework): one-hot encode locality and furnishing INSIDE a Pipeline (ColumnTransformer).
#     Print how many columns come out and the new test MAE.
# TODO

# R4 (F3.16, homework): decision trees with max_depth 1, 2, 4, 6, 10, None. Print train and test MAE for each.
#     Which depth would you pick, and why?
# TODO
