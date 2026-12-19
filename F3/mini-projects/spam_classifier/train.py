"""Train, compare and evaluate your spam classifier (STARTER). Run from spam_classifier/:  python3 train.py
Steps (fill in each TODO, in this order):"""
from sklearn.model_selection import StratifiedKFold, train_test_split
from spam.data import load
from spam.model import build_pipeline

SEED = 42
df = load()
# 1. Lock away a final test set (20%, stratify=y). Use it ONCE, at the very end.
X_dev, X_test, y_dev, y_test = train_test_split(df["text"], df["y"], test_size=0.2, stratify=df["y"], random_state=SEED)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

# 2. TODO: compare a baseline (DummyClassifier) and at least 2 pipelines with cross_validate on X_dev
#          (accuracy, precision, recall, f1). Print a table.
# 3. TODO: cross_val_predict(..., method="predict_proba") on X_dev → try thresholds → choose one for a bank
#          (blocking a real OTP is worse than letting one spam through). Print the table you used.
# 4. TODO: look at 5 misclassified messages (out-of-fold). Why did the model get each one wrong?
# 5. TODO: fit on all of X_dev, then score X_test ONCE: precision, recall, confusion matrix.
# 6. TODO: joblib.dump({"pipeline": ..., "threshold": ...}, "spam_model.joblib")
