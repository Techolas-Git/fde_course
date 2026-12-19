"""B1.02 demo 3: embeddings and attention with tiny made-up numbers.

Part 1: embeddings are lists of numbers; similar meanings point in similar directions.
Part 2: scaled dot-product attention for the sentence "bank loan rate".
Each word asks (query) every word (keys) how relevant it is, softmax turns the scores
into weights that add up to 1, and the output is a weighted mix of the values.
"""
import numpy as np

np.set_printoptions(precision=2, suppress=True)

print("PART 1 · Cosine similarity of toy embeddings")
emb = {
    "doctor": np.array([0.9, 0.8, 0.1]),
    "nurse":  np.array([0.8, 0.9, 0.2]),
    "rice":   np.array([0.1, 0.2, 0.9]),
}
def cos(a, b):
    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
print(f"doctor vs nurse: {cos(emb['doctor'], emb['nurse']):.2f}")
print(f"doctor vs rice : {cos(emb['doctor'], emb['rice']):.2f}")

print()
print("PART 2 · Attention for 'bank loan rate'")
tokens = ["bank", "loan", "rate"]
X = np.array([[1.0, 0.0, 1.0, 0.0],
              [1.0, 1.0, 0.0, 0.0],
              [0.0, 1.0, 1.0, 1.0]])
rng = np.random.default_rng(18)
Wq, Wk, Wv = (rng.normal(0, 0.8, (4, 4)) for _ in range(3))
Q, K, V = X @ Wq, X @ Wk, X @ Wv
scores = Q @ K.T / np.sqrt(K.shape[1])
weights = np.exp(scores) / np.exp(scores).sum(axis=1, keepdims=True)
print("attention weights (row = word asking, column = word looked at):")
print("        " + "  ".join(f"{t:>5}" for t in tokens))
for t, row in zip(tokens, weights):
    print(f"{t:>6}  " + "  ".join(f"{v:>5.2f}" for v in row))
print("each row sums to:", weights.sum(axis=1))
print("output shape:", (weights @ V).shape, "(one new vector per word)")
