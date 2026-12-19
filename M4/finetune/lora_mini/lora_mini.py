"""LoRA you can see: a tiny model in NumPy, on your laptop's CPU, in a few seconds.

    python3 finetune/lora_mini/lora_mini.py                 # base vs LoRA vs full fine-tuning
    python3 finetune/lora_mini/lora_mini.py --rank 1        # Exercise L2: change one setting
    python3 finetune/lora_mini/lora_mini.py --epochs 300    # ...or train much longer and watch validation

The story is the same as the Colab lab, at toy size:
  1. A BASE model learned sentiment from English reviews only. We freeze it (never change its weights).
  2. Our client's customers also write Manglish. The base model struggles with words it never saw.
  3. LoRA adds a small trainable add-on (two thin matrices, A and B) beside each frozen weight matrix.
     Only the add-on learns. The add-on is a few KB; the base stays untouched and shareable.
  4. Compare on the SAME test set: base, LoRA, and full fine-tuning (every weight changes).
This is NOT a language model. It's a bag-of-words classifier, small enough to read every line.
"""
import argparse, json, os, re, time, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
LABELS = ["positive", "negative", "neutral"]
D, H = 512, 32                       # input features, hidden units


def load(split):
    return [json.loads(l) for l in open(os.path.join(DATA, f"reviews_{split}.jsonl"))]


def features(rows):
    """Bag of words, hashed into D buckets (so we never need a vocabulary file)."""
    X = np.zeros((len(rows), D), dtype=np.float32)
    for i, r in enumerate(rows):
        for w in re.findall(r"[a-z]+", r["text"].lower()):
            X[i, zlib.crc32(w.encode()) % D] += 1.0
    X /= np.maximum(1, np.linalg.norm(X, axis=1, keepdims=True))
    y = np.array([LABELS.index(r["label"]) for r in rows])
    return X, y


class Net:
    def __init__(self, rng):
        self.W1 = rng.normal(0, 0.1, (D, H)); self.b1 = np.zeros(H)
        self.W2 = rng.normal(0, 0.1, (H, 3)); self.b2 = np.zeros(3)
        self.lora = None

    def add_lora(self, r, alpha, rng):
        """A starts small and random, B starts at zero, so at first the add-on changes nothing."""
        self.lora = {"A1": rng.normal(0, 0.01, (D, r)), "B1": np.zeros((r, H)),
                     "A2": rng.normal(0, 0.01, (H, r)), "B2": np.zeros((r, 3)), "s": alpha / r}

    def weights(self):
        if not self.lora:
            return self.W1, self.W2
        L = self.lora
        return self.W1 + L["s"] * L["A1"] @ L["B1"], self.W2 + L["s"] * L["A2"] @ L["B2"]

    def forward(self, X):
        W1, W2 = self.weights()
        z1 = X @ W1 + self.b1
        h = np.maximum(z1, 0)
        z2 = h @ W2 + self.b2
        p = np.exp(z2 - z2.max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
        return z1, h, p

    def grads(self, X, y):
        W1, W2 = self.weights()
        z1, h, p = self.forward(X)
        dz2 = p.copy(); dz2[np.arange(len(y)), y] -= 1; dz2 /= len(y)
        dW2, db2 = h.T @ dz2, dz2.sum(0)
        dz1 = (dz2 @ W2.T) * (z1 > 0)
        dW1, db1 = X.T @ dz1, dz1.sum(0)
        return dW1, db1, dW2, db2

    def accuracy(self, X, y):
        return float((self.forward(X)[2].argmax(1) == y).mean())


def train(net, X, y, Xv, yv, epochs, lr, mode, log_every=0):
    """mode: 'full' changes every weight; 'lora' changes only A and B (the base is frozen)."""
    if mode == "full":
        params = {"W1": net.W1, "b1": net.b1, "W2": net.W2, "b2": net.b2}
    else:
        params = {k: v for k, v in net.lora.items() if k != "s"}
    m = {k: np.zeros_like(v) for k, v in params.items()}; v2 = {k: np.zeros_like(v) for k, v in params.items()}
    history = []
    for ep in range(1, epochs + 1):
        dW1, db1, dW2, db2 = net.grads(X, y)
        if mode == "full":
            g = {"W1": dW1, "b1": db1, "W2": dW2, "b2": db2}
        else:
            L = net.lora; s = L["s"]
            g = {"A1": s * dW1 @ L["B1"].T, "B1": s * L["A1"].T @ dW1, "A2": s * dW2 @ L["B2"].T, "B2": s * L["A2"].T @ dW2}
        for k in params:                                  # Adam update
            m[k] = 0.9 * m[k] + 0.1 * g[k]; v2[k] = 0.999 * v2[k] + 0.001 * g[k] ** 2
            params[k] -= lr * (m[k] / (1 - 0.9 ** ep)) / (np.sqrt(v2[k] / (1 - 0.999 ** ep)) + 1e-8)
        if log_every and ep % log_every == 0:
            history.append((ep, net.accuracy(X, y), net.accuracy(Xv, yv)))
    return history


def report(name, net, Xt, yt, test_rows, trainable, secs):
    pred = net.forward(Xt)[2].argmax(1)
    langs = np.array([r["lang"] for r in test_rows])
    acc = lambda mask: float((pred[mask] == yt[mask]).mean())
    print(f"{name:<22}{acc(langs == langs):>8.1%}{acc(langs == 'en'):>9.1%}{acc(langs == 'manglish'):>10.1%}"
          f"{trainable:>12,}{secs:>9.2f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rank", type=int, default=4, help="LoRA rank r: how thin the add-on is")
    ap.add_argument("--alpha", type=float, default=8.0, help="LoRA scaling (the add-on is multiplied by alpha / r)")
    ap.add_argument("--epochs", type=int, default=150)
    ap.add_argument("--lr", type=float, default=0.01)
    a = ap.parse_args()
    rng = np.random.default_rng(17)
    train_rows, val_rows, test_rows = load("train"), load("val"), load("test")
    X, y = features(train_rows); Xv, yv = features(val_rows); Xt, yt = features(test_rows)
    en = np.array([r["lang"] == "en" for r in train_rows])

    # 1. the BASE model: trained on English reviews only, then frozen
    base = Net(rng)
    t0 = time.perf_counter(); train(base, X[en], y[en], Xv, yv, 300, 0.01, "full"); base_secs = time.perf_counter() - t0
    frozen = {k: getattr(base, k).copy() for k in ("W1", "b1", "W2", "b2")}

    def copy_of_base():
        n = Net(rng)
        for k, v in frozen.items():
            setattr(n, k, v.copy())
        return n

    print(f"train {len(train_rows)} | val {len(val_rows)} | test {len(test_rows)} reviews (English + Manglish)\n")
    print(f"{'model':<22}{'test acc':>8}{'English':>9}{'Manglish':>10}{'trainable':>12}{'time':>10}")
    report("base (English only)", base, Xt, yt, test_rows, 0, 0.0)

    # 2. LoRA: freeze the base, train only the add-on
    lo = copy_of_base(); lo.add_lora(a.rank, a.alpha, rng)
    t0 = time.perf_counter(); hist = train(lo, X, y, Xv, yv, a.epochs, a.lr, "lora", log_every=max(1, a.epochs // 5))
    lora_params = sum(v.size for k, v in lo.lora.items() if k != "s")
    report(f"LoRA (r={a.rank})", lo, Xt, yt, test_rows, lora_params, time.perf_counter() - t0)
    assert all(np.array_equal(getattr(lo, k), v) for k, v in frozen.items()), "base weights changed!"

    # 3. full fine-tuning: every weight changes
    ft = copy_of_base()
    t0 = time.perf_counter(); train(ft, X, y, Xv, yv, a.epochs, a.lr, "full")
    full_params = sum(getattr(ft, k).size for k in ("W1", "b1", "W2", "b2"))
    report("full fine-tune", ft, Xt, yt, test_rows, full_params, time.perf_counter() - t0)

    out = os.path.join(HERE, "lora_adapter.npz")
    np.savez(out, **{k: v for k, v in lo.lora.items() if k != "s"})
    print(f"\nBase weights unchanged after LoRA training: yes (checked)")
    print(f"LoRA trains {lora_params / full_params:.1%} of the weights. Saved adapter: {os.path.getsize(out) / 1024:.0f} KB "
          f"(the full model would be {full_params * 8 / 1024:.0f} KB)")
    print("\nLoRA training, accuracy by epoch (train / validation):")
    for ep, tr, va in hist:
        print(f"  epoch {ep:>4}: {tr:.1%} / {va:.1%}")


if __name__ == "__main__":
    main()
