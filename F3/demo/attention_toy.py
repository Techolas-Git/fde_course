"""F3.23: attention as "which other words matter for this word".
Each word gets a small vector. The QUERY of one word is compared (dot product) with the KEY of every word,
then softmax turns the scores into weights that add up to 1.
The vectors here are HAND-MADE toy numbers so the maths is visible; a real transformer LEARNS them."""
import numpy as np

words = ["The", "car", "was", "cheap", "because", "it", "had", "high", "kilometres"]
# toy keys: [is-a-thing, is-a-price-word, is-a-reason-word, is-a-number-word]
K = np.array([
    [0.1, 0.0, 0.0, 0.0],   # The
    [1.0, 0.2, 0.0, 0.1],   # car
    [0.0, 0.0, 0.1, 0.0],   # was
    [0.1, 1.0, 0.2, 0.0],   # cheap
    [0.0, 0.1, 1.0, 0.0],   # because
    [0.6, 0.0, 0.0, 0.0],   # it
    [0.0, 0.0, 0.1, 0.0],   # had
    [0.0, 0.3, 0.0, 0.8],   # high
    [0.4, 0.2, 0.0, 1.0],   # kilometres
])
q_it = np.array([5.0, 0.3, 0.0, 0.2])       # the word "it" is asking: "which THING am I?"

scores = K @ q_it / np.sqrt(len(q_it))       # dot product, scaled
weights = np.exp(scores) / np.exp(scores).sum()   # softmax
print('Attention weights for the word "it":')
for w, a in sorted(zip(words, weights), key=lambda p: -p[1]):
    print(f"  {w:<11} {a:.2f}  {'#' * int(a * 50)}")
print(f"  (weights add up to {weights.sum():.2f})")
