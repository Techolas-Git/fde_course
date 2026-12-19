"""F3.23: how an LLM picks the next token, and what temperature does.
The model gives a score (logit) to every possible next token. Softmax turns scores into probabilities.
Temperature divides the scores first: low = sharper (almost always the top word), high = flatter (more surprises).
The scores below are made-up toy numbers for: "Kochi is famous for its ..." """
import numpy as np

tokens = ["backwaters", "beaches", "fish", "metro", "rain"]
logits = np.array([3.0, 2.2, 1.8, 1.0, 0.8])

def probs(T):
    z = logits / T
    e = np.exp(z - z.max())
    return e / e.sum()

for T in (0.2, 1.0, 1.5):
    p = probs(T)
    print(f"temperature {T}: " + "  ".join(f"{t} {x:.2f}" for t, x in zip(tokens, p)))
    rng = np.random.default_rng(7)
    picks = rng.choice(tokens, size=8, p=p)
    print(f"   8 samples: {', '.join(picks)}\n")
