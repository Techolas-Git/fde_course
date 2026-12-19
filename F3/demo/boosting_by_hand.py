"""F3.18: boosting by hand, so you can see what XGBoost does inside.
Start with one guess (the median). Each new small tree learns the CURRENT mistakes; we add a little of it.
Run from F3/:  python3 demo/boosting_by_hand.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor
from house_ml import load, preprocessor

X, y = load()
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
prep = preprocessor().fit(X_tr)
A_tr, A_te = prep.transform(X_tr), prep.transform(X_te)

LEARNING_RATE = 0.3
pred_tr = np.full(len(y_tr), np.median(y_tr))
pred_te = np.full(len(y_te), np.median(y_tr))
print(f"{'trees':>5}{'train MAE':>11}{'test MAE':>10}")
print(f"{0:>5}{mean_absolute_error(y_tr, pred_tr):>11.1f}{mean_absolute_error(y_te, pred_te):>10.1f}")
for t in range(1, 201):
    mistakes = y_tr - pred_tr                                   # what we still get wrong
    tree = DecisionTreeRegressor(max_depth=2, random_state=t).fit(A_tr, mistakes)
    pred_tr += LEARNING_RATE * tree.predict(A_tr)               # fix a little of it
    pred_te += LEARNING_RATE * tree.predict(A_te)
    if t in (1, 2, 3, 5, 10, 20, 50, 100, 200):
        print(f"{t:>5}{mean_absolute_error(y_tr, pred_tr):>11.1f}{mean_absolute_error(y_te, pred_te):>10.1f}")
