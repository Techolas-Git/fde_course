"""B1.01 demo 3: bias vs variance, then L1 vs L2 regularisation.

Part 1: fit polynomials of degree 1, 4 and 15 to noisy data (monthly AC sales in a Kochi shop
against temperature, synthetic). Watch training error fall while test error goes up again.
Part 2: 10 features, only 3 matter. L1 (Lasso) sets the useless ones to exactly 0;
L2 (Ridge) only shrinks them.
"""
import numpy as np
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

rng = np.random.default_rng(18)
x = np.sort(rng.uniform(24, 36, 60)).reshape(-1, 1)          # temperature in °C
y = 2.0 * (x[:, 0] - 24) ** 1.5 + rng.normal(0, 4, 60)         # AC units sold
x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=0.4, random_state=1)

print("PART 1 · Bias vs variance")
print("degree   train MSE   test MSE")
for deg in [1, 4, 15]:
    m = make_pipeline(StandardScaler(), PolynomialFeatures(deg), LinearRegression()).fit(x_tr, y_tr)
    tr = mean_squared_error(y_tr, m.predict(x_tr))
    te = mean_squared_error(y_te, m.predict(x_te))
    print(f"{deg:>4}     {tr:>8.1f}   {te:>9.1f}")

print()
print("PART 2 · L1 vs L2 (10 features, only the first 3 matter)")
X = rng.normal(size=(200, 10))
true_w = np.array([4.0, -3.0, 2.0, 0, 0, 0, 0, 0, 0, 0])
y2 = X @ true_w + rng.normal(0, 1, 200)
ridge = Ridge(alpha=10).fit(X, y2)
lasso = Lasso(alpha=0.3).fit(X, y2)
np.set_printoptions(precision=2, suppress=True)
print("true  :", true_w)
print("ridge :", ridge.coef_)
print("lasso :", lasso.coef_)
print(f"weights exactly 0 -> ridge: {(ridge.coef_ == 0).sum()}, lasso: {(lasso.coef_ == 0).sum()}")
