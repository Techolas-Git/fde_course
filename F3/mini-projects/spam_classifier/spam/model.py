"""Spam classifier pipelines (STARTER). Fill in the TODOs."""
from sklearn.pipeline import Pipeline

# TODO (F3.20): set this from out-of-fold probabilities in train.py, and explain the choice in your README.
THRESHOLD = 0.5


def build_pipeline(kind="nb"):
    """Return ONE Pipeline: TfidfVectorizer → model. kind is "nb" (MultinomialNB) or "logreg" (LogisticRegression)."""
    raise NotImplementedError("TODO: Pipeline([('tfidf', TfidfVectorizer(...)), ('model', ...)])")


def spam_probability(pipe, texts):
    """Probability of spam for each text (a number from 0 to 1)."""
    return pipe.predict_proba(list(texts))[:, 1]


def predict_message(pipe, text, threshold=THRESHOLD):
    """Return 1 to block as spam, 0 to deliver."""
    raise NotImplementedError("TODO: compare spam_probability(...) with threshold")
