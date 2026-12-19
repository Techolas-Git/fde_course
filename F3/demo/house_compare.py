"""F3.18 demo: the house price model comparison, chosen by 5-fold cross-validated MAE.
Run from F3/:  python3 demo/house_compare.py   (writes demo/MODEL_COMPARISON_house.md)"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import GridSearchCV, KFold, cross_val_score, train_test_split
from sklearn.inspection import permutation_importance
from sklearn.tree import DecisionTreeRegressor
from house_ml import load, model_pipeline, NUMERIC, CATEGORICAL
from common.boost import make_booster, BOOSTER_NAME

X, y = load()
# The final test set is locked away now and used ONCE, at the very end.
X_dev, X_test, y_dev, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
cv = KFold(n_splits=5, shuffle=True, random_state=42)

# 1. Tune the tree depth with GridSearchCV (it cross-validates every setting on X_dev only)
grid = GridSearchCV(model_pipeline(DecisionTreeRegressor(random_state=42)),
                    {"model__max_depth": [3, 5, 8, None], "model__min_samples_leaf": [1, 5, 10]},
                    cv=cv, scoring="neg_mean_absolute_error")
grid.fit(X_dev, y_dev)
best_tree = grid.best_params_
print("Grid search best tree:", best_tree, f"CV MAE {-grid.best_score_:.1f}")

candidates = {
    "Baseline (median)": DummyRegressor(strategy="median"),
    "Linear regression": model_pipeline(LinearRegression()),
    "Decision tree (tuned)": model_pipeline(DecisionTreeRegressor(max_depth=best_tree["model__max_depth"],
                                min_samples_leaf=best_tree["model__min_samples_leaf"], random_state=42)),
    "Random forest (300 trees)": model_pipeline(RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=42, n_jobs=1)),
    "Boosting (300 trees, depth 3, lr 0.05)": model_pipeline(make_booster("regressor", n_estimators=300, max_depth=3, learning_rate=0.05)),
}
print(f"Booster used: {BOOSTER_NAME}\n")
results = []
for name, m in candidates.items():
    scores = -cross_val_score(m, X_dev, y_dev, cv=cv, scoring="neg_mean_absolute_error")
    results.append((name, scores.mean(), scores.std()))
    print(f"{name:<40} CV MAE {scores.mean():5.1f} ± {scores.std():4.1f}  folds {np.round(scores, 1).tolist()}")

winner = min(results[1:], key=lambda r: r[1])[0]
final = candidates[winner].fit(X_dev, y_dev)
test_mae = mean_absolute_error(y_test, final.predict(X_test))
base_test = mean_absolute_error(y_test, candidates["Baseline (median)"].fit(X_dev, y_dev).predict(X_test))
print(f"\nWinner by CV MAE: {winner}")
print(f"Final test MAE (used once): ₹{test_mae:.1f} lakh   vs baseline ₹{base_test:.1f} lakh")

# Feature importance: how much the test MAE gets worse when one column is shuffled
imp = permutation_importance(final, X_test, y_test, scoring="neg_mean_absolute_error", n_repeats=10, random_state=42)
order = np.argsort(-imp.importances_mean)
print("\nPermutation importance (MAE rise in ₹ lakh when the column is shuffled):")
for i in order:
    print(f"  {X.columns[i]:<22}{imp.importances_mean[i]:6.1f}")

# Error analysis: where does the winner miss most?
err = X_test.copy(); err["actual"] = y_test; err["predicted"] = final.predict(X_test).round(1)
err["miss"] = (err["predicted"] - err["actual"]).round(1)
print("\nBiggest misses:")
print(err.reindex(err["miss"].abs().sort_values(ascending=False).index).head(5)[["locality", "area_sqft", "bedrooms", "actual", "predicted", "miss"]].to_string())

lines = ["# Model comparison: house price predictor (F3.16–F3.20)", "",
         "Metric: MAE in ₹ lakh (average miss). 5-fold cross-validation on 384 development rows; 96 test rows kept aside and used once.", "",
         "| Model | Settings | CV MAE (₹ lakh) | Notes |", "|---|---|---|---|"]
notes = {"Baseline (median)": "the bar to beat", "Linear regression": "easy to explain",
         "Decision tree (tuned)": f"depth {best_tree['model__max_depth']}, leaf {best_tree['model__min_samples_leaf']} from grid search",
         "Random forest (300 trees)": "min_samples_leaf=2", "Boosting (300 trees, depth 3, lr 0.05)": BOOSTER_NAME}
for name, m, s in results:
    lines.append(f"| {name}{' **(chosen)**' if name == winner else ''} | {notes[name]} | {m:.1f} ± {s:.1f} | |")
lines += ["", f"Final test MAE of the chosen model: **₹{test_mae:.1f} lakh** (baseline ₹{base_test:.1f} lakh)."]
(HERE / "MODEL_COMPARISON_house.md").write_text("\n".join(lines) + "\n")
print("\nwrote demo/MODEL_COMPARISON_house.md")
