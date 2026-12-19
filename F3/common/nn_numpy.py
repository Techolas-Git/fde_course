"""A tiny neural network written in plain NumPy, step by step.

It does exactly what the PyTorch training loop does, but with every step written out:
    forward pass -> loss -> backward pass (gradients) -> step (update the weights)
Use it to SEE what PyTorch does for you. In real projects, use PyTorch.

    net = TinyNet([n_inputs, 16, 1], seed=42)
    hist = net.fit(X_train, y_train, X_val, y_val, epochs=200, lr=0.01, batch_size=32)
"""
import numpy as np


def relu(z):
    return np.maximum(0, z)


class TinyNet:
    def __init__(self, sizes, seed=42, task="regression"):
        rng = np.random.default_rng(seed)
        self.task = task
        # one weight matrix W and one bias vector b per layer ("He" start: small random numbers)
        self.W = [rng.normal(0, np.sqrt(2 / a), (a, b)) for a, b in zip(sizes[:-1], sizes[1:])]
        self.b = [np.zeros(b) for b in sizes[1:]]
        self.m = [np.zeros_like(p) for p in self.W + self.b]  # Adam memory
        self.v = [np.zeros_like(p) for p in self.W + self.b]
        self.t = 0

    # ── forward pass: weighted sum (dot product) + activation, layer by layer ──
    def forward(self, X, keep=False):
        acts, zs = [X], []
        a = X
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            z = a @ W + b
            zs.append(z)
            a = relu(z) if i < len(self.W) - 1 else z  # no activation on the last layer
            acts.append(a)
        if self.task == "classification":
            e = np.exp(a - a.max(axis=1, keepdims=True))
            a = e / e.sum(axis=1, keepdims=True)
            acts[-1] = a
        return (a, acts, zs) if keep else a

    def loss(self, out, y):
        if self.task == "classification":
            return float(-np.mean(np.log(out[np.arange(len(y)), y] + 1e-12)))
        return float(np.mean((out.ravel() - y) ** 2))

    # ── backward pass: how much each weight is to blame for the loss ──
    def backward(self, acts, zs, y):
        n = len(y)
        out = acts[-1]
        if self.task == "classification":
            delta = out.copy()
            delta[np.arange(n), y] -= 1
            delta /= n
        else:
            delta = (2 / n) * (out - y.reshape(-1, 1))
        gW, gb = [None] * len(self.W), [None] * len(self.b)
        for i in reversed(range(len(self.W))):
            gW[i] = acts[i].T @ delta
            gb[i] = delta.sum(axis=0)
            if i > 0:
                delta = (delta @ self.W[i].T) * (zs[i - 1] > 0)
        return gW, gb

    # ── step: move every weight a little bit downhill (Adam, like torch.optim.Adam) ──
    def step(self, gW, gb, lr, b1=0.9, b2=0.999, eps=1e-8):
        self.t += 1
        params, grads = self.W + self.b, gW + gb
        for k, (p, g) in enumerate(zip(params, grads)):
            self.m[k] = b1 * self.m[k] + (1 - b1) * g
            self.v[k] = b2 * self.v[k] + (1 - b2) * g * g
            mh = self.m[k] / (1 - b1 ** self.t)
            vh = self.v[k] / (1 - b2 ** self.t)
            p -= lr * mh / (np.sqrt(vh) + eps)

    def fit(self, X, y, Xv=None, yv=None, epochs=100, lr=0.01, batch_size=32, seed=0, patience=None, verbose_every=0):
        """Returns history: list of (epoch, train_loss, val_loss). patience = early stopping."""
        rng = np.random.default_rng(seed)
        hist, best, best_state, wait = [], np.inf, None, 0
        for ep in range(1, epochs + 1):
            idx = rng.permutation(len(X))
            for s in range(0, len(X), batch_size):        # one batch at a time
                bi = idx[s:s + batch_size]
                out, acts, zs = self.forward(X[bi], keep=True)   # 1. forward
                gW, gb = self.backward(acts, zs, y[bi])           # 2-3. loss -> backward
                self.step(gW, gb, lr)                             # 4. step
            tr = self.loss(self.forward(X), y)
            va = self.loss(self.forward(Xv), yv) if Xv is not None else float("nan")
            hist.append((ep, tr, va))
            if verbose_every and (ep == 1 or ep % verbose_every == 0):
                print(f"epoch {ep:>4}  train loss {tr:10.3f}  val loss {va:10.3f}")
            if patience is not None and Xv is not None:
                if va < best - 1e-9:
                    best, wait = va, 0
                    best_state = ([w.copy() for w in self.W], [b.copy() for b in self.b], ep)
                else:
                    wait += 1
                    if wait >= patience:
                        break
        if best_state is not None:
            self.W, self.b, self.best_epoch = best_state[0], best_state[1], best_state[2]
        return hist

    def predict(self, X):
        out = self.forward(X)
        return out.argmax(axis=1) if self.task == "classification" else out.ravel()
