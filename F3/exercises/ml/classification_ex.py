"""F3.16–F3.20 · Classification exercises C1–C4 (starter). Data: the course SMS set.
Run from F3/:  python3 exercises/ml/classification_ex.py   — fill in every TODO."""
import sys
sys.path.insert(0, ".")          # run from F3/ so common/ imports work
from common.sms_features import features, load_sms
from sklearn.model_selection import train_test_split

df = load_sms()                      # duplicates already dropped; y = 1 for spam
X, y = features(df["text"]), df["y"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)

# C1 (F3.17, in class): LogisticRegression on X. For thresholds 0.3, 0.5 and 0.8 print precision, recall
#     and how many REAL messages would be blocked. Which threshold would a bank choose?
# TODO

# C2 (F3.17, in class): DecisionTreeClassifier with max_depth=3 and with no limit. Print train and test accuracy.
#     Print the depth-3 tree as rules with sklearn.tree.export_text.
# TODO

# C3 (F3.17, homework): TF-IDF on data/ten_sentences.txt (use stop_words="english").
#     For each sentence print its 2 highest-scoring words. Why do rare words score higher?
# TODO

# C4 (F3.17, homework): make an imbalanced set (all ham + spam = 5% of rows). Train LogisticRegression on TF-IDF
#     with class_weight=None and class_weight="balanced". Compare accuracy, precision and recall. What does accuracy hide?
# TODO
