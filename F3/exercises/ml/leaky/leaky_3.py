"""LEAKY PIPELINE 3 of 3. The test set isn't really "new" here.
Find it, explain it in one sentence, fix it, and rerun. Run from F3/:  python3 exercises/ml/leaky/leaky_3.py"""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import recall_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import Pipeline

df = pd.read_csv("data/sms_course_india.csv")
y = (df["label"] == "spam").astype(int)
X_tr, X_te, y_tr, y_te = train_test_split(df["text"], y, test_size=0.25, stratify=y, random_state=7)
pipe = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2))), ("tree", DecisionTreeClassifier(random_state=0))]).fit(X_tr, y_tr)
print(f"Spam recall on test: {recall_score(y_te, pipe.predict(X_te)):.3f}")
print(f"Test messages: {len(X_te)}")
