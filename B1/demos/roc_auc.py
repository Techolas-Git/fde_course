"""B1.01 demo 2: the ROC curve and AUC.

Scenario: a co-operative bank in Kottayam predicts which loan applicants will miss payments.
Data is synthetic (made for the course). We train a logistic regression, then move the
decision threshold and watch the true-positive rate and false-positive rate change.
"""
import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split

X, y = make_classification(n_samples=2000, n_features=6, n_informative=4, weights=[0.85, 0.15],
                           class_sep=0.9, random_state=18)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=18, stratify=y)

model = LogisticRegression(max_iter=1000).fit(X_tr, y_tr)
scores = model.predict_proba(X_te)[:, 1]          # probability of "will miss payments"

print(f"test rows: {len(y_te)}, real defaulters: {y_te.sum()}")
print("threshold   TPR (recall)   FPR    flagged")
for t in [0.9, 0.7, 0.5, 0.3, 0.1]:
    pred = scores >= t
    tpr = (pred & (y_te == 1)).sum() / (y_te == 1).sum()
    fpr = (pred & (y_te == 0)).sum() / (y_te == 0).sum()
    print(f"   {t:.1f}        {tpr:.2f}         {fpr:.2f}    {pred.sum():>4}")

auc = roc_auc_score(y_te, scores)
print(f"AUC = {auc:.3f}")

# A random model scores AUC ≈ 0.5
rng = np.random.default_rng(0)
print(f"AUC of random scores = {roc_auc_score(y_te, rng.random(len(y_te))):.3f}")

# Save the curve so the infographic and animation use the real numbers
fpr, tpr, thr = roc_curve(y_te, scores, drop_intermediate=False)
np.savez("roc_points.npz", fpr=fpr, tpr=tpr, thr=thr, auc=auc, y=y_te, scores=scores)
