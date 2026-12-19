"""F3.21 demo: does a neural network beat the F3.18 winner on the house prices?
Same 384 development rows, same 5-fold cross-validation, MAE in ₹ lakh."""
import sys, pathlib, warnings
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
warnings.filterwarnings("ignore")
import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from common.house_data import load, model_pipeline, preprocessor, split
from common.boost import make_booster, BOOSTER_NAME
from common.nn_numpy import TinyNet

X, y = load()
X_dev, X_test, y_dev, y_test = split(X, y)
cv = KFold(5, shuffle=True, random_state=42)

def nn(hidden, max_iter=2000):
    # scale the target too: networks learn badly when the answer is in the hundreds
    return TransformedTargetRegressor(MLPRegressor(hidden_layer_sizes=hidden, max_iter=max_iter, learning_rate_init=0.003,
                                                   early_stopping=True, n_iter_no_change=50, random_state=42),
                                      transformer=StandardScaler())

models = {
    "Baseline (median)": DummyRegressor(strategy="median"),
    "Linear regression": LinearRegression(),
    "Boosting (F3.18 winner)": make_booster("regressor", n_estimators=300, max_depth=3, learning_rate=0.05),
    "Neural net, 1 layer (16)": nn((16,)),
    "Neural net, 2 layers (32, 16)": nn((32, 16)),
    "Neural net, 3 layers (64, 32, 16)": nn((64, 32, 16)),
}
print(f"Booster: {BOOSTER_NAME}\n")
rows = []
for name, m in models.items():
    s = -cross_val_score(model_pipeline(m), X_dev, y_dev, cv=cv, scoring="neg_mean_absolute_error")
    rows.append((name, s.mean(), s.std()))
    print(f"{name:<36} CV MAE {s.mean():5.1f} ± {s.std():3.1f}")

# the hand-written NumPy network, same folds
maes = []
for tr, va in cv.split(X_dev):
    p = preprocessor().fit(X_dev.iloc[tr])
    net = TinyNet([p.transform(X_dev.iloc[:1]).shape[1], 32, 16, 1], seed=42)
    net.fit(p.transform(X_dev.iloc[tr]), y_dev.iloc[tr].to_numpy() / 100, epochs=300, lr=0.003)
    maes.append(np.mean(np.abs(net.predict(p.transform(X_dev.iloc[va])) * 100 - y_dev.iloc[va].to_numpy())))
print(f"{'NumPy net (32, 16), our own loop':<36} CV MAE {np.mean(maes):5.1f} ± {np.std(maes):3.1f}")
rows.append(("NumPy net (32, 16), our own loop", np.mean(maes), np.std(maes)))

best = min(rows[1:], key=lambda r: r[1])
print(f"\nWinner: {best[0]}")
