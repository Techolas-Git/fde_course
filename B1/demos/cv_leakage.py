"""B1.01 demo 4: cross-validation, leakage and imbalanced data.

Part 1: 5-fold cross-validation gives 5 scores, not one lucky split.
Part 2: target leakage. A column filled in *after* the outcome ("collection_calls") makes the
model look brilliant in testing and useless in real life.
Part 3: imbalanced data. class_weight="balanced" trades precision for recall.
"""
import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score
from sklearn.model_selection import cross_val_score, train_test_split

X, y = make_classification(n_samples=1500, n_features=5, n_informative=3, weights=[0.9, 0.1],
                           class_sep=0.8, random_state=7)

print("PART 1 · 5-fold cross-validation (ROC AUC)")
scores = cross_val_score(LogisticRegression(max_iter=1000), X, y, cv=5, scoring="roc_auc")
print("fold scores:", np.round(scores, 3), f"mean {scores.mean():.3f} ± {scores.std():.3f}")

print()
print("PART 2 · Target leakage")
rng = np.random.default_rng(7)
collection_calls = y * rng.integers(2, 6, len(y)) + rng.integers(0, 2, len(y))  # only known AFTER a default
X_leak = np.column_stack([X, collection_calls])
honest = cross_val_score(LogisticRegression(max_iter=1000), X, y, cv=5, scoring="roc_auc").mean()
leaky = cross_val_score(LogisticRegression(max_iter=1000), X_leak, y, cv=5, scoring="roc_auc").mean()
print(f"AUC without the leaky column: {honest:.3f}")
print(f"AUC with 'collection_calls':  {leaky:.3f}  <- too good to be true")

print()
print("PART 3 · Imbalanced data (10% positives)")
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=7, stratify=y)
for cw in [None, "balanced"]:
    m = LogisticRegression(max_iter=1000, class_weight=cw).fit(X_tr, y_tr)
    p = m.predict(X_te)
    print(f"class_weight={str(cw):<9} precision {precision_score(y_te, p):.2f}  recall {recall_score(y_te, p):.2f}")
