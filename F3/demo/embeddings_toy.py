"""F3.23: embeddings = meaning turned into numbers. Similar meaning -> vectors that point the same way.
Cosine similarity (F3.01) measures that: 1 = same direction, 0 = unrelated.
These 4-number vectors are HAND-MADE so you can read them: [vehicle, money, food, weather].
A real embedding model gives 384 or more numbers per sentence, learnt from text (see the tokens_embeddings notebook)."""
import numpy as np

phrases = {
    "car loan":          [0.9, 0.8, 0.0, 0.0],
    "vehicle finance":   [0.8, 0.9, 0.0, 0.0],
    "two-wheeler EMI":   [0.5, 0.9, 0.0, 0.3],
    "fish curry":        [0.0, 0.1, 1.0, 0.0],
    "monsoon rain":      [0.0, 0.0, 0.1, 1.0],
}

def cos(a, b):
    a, b = np.array(a), np.array(b)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

base = "car loan"
print(f"similarity to '{base}':")
for p, v in phrases.items():
    if p != base:
        print(f"  {p:<16} {cos(phrases[base], v):.2f}")
