"""F3.22 lab (real run, CPU, seconds): a small network that recognises handwritten digits.
"Images are just numbers": each digit is an 8x8 grid of greys (0-16) = 64 numbers.
Data: scikit-learn's built-in digits set (1,797 images; UCI ML hand-written digits, CC BY 4.0). No download needed."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from common.nn_numpy import TinyNet

d = load_digits()
X, y = d.data / 16.0, d.target                         # scale 0..16 -> 0..1
print("one image as numbers (first 2 rows of 8):")
print(d.images[0][:2].astype(int))
print("label:", d.target[0], "\n")

X_tr, X_rest, y_tr, y_rest = train_test_split(X, y, test_size=0.4, random_state=42, stratify=y)
X_val, X_te, y_val, y_te = train_test_split(X_rest, y_rest, test_size=0.5, random_state=42, stratify=y_rest)
print(f"train {len(X_tr)}  validation {len(X_val)}  test {len(X_te)}\n")

def acc(net, X, y):
    return (net.predict(X) == y).mean() * 100

# 1. Overfitting on purpose: only 150 training images, a big network, no early stopping
small = slice(0, 150)
net = TinyNet([64, 256, 10], seed=1, task="classification")
hist = net.fit(X_tr[small], y_tr[small], X_val, y_val, epochs=150, lr=0.003, batch_size=16)
print("A) 150 training images, 150 epochs, no early stopping")
for ep, tr, va in hist:
    if ep in (1, 10, 25, 50, 100, 150):
        print(f"   epoch {ep:>3}  train loss {tr:.3f}  val loss {va:.3f}")
best = min(hist, key=lambda h: h[2])
print(f"   val loss was lowest at epoch {best[0]} ({best[2]:.3f}) then rose: overfitting")
print(f"   train accuracy {acc(net, X_tr[small], y_tr[small]):.1f}%   validation accuracy {acc(net, X_val, y_val):.1f}%\n")

# 2. All 1,078 training images + early stopping (patience 10)
net = TinyNet([64, 64, 10], seed=1, task="classification")
hist = net.fit(X_tr, y_tr, X_val, y_val, epochs=200, lr=0.003, batch_size=32, patience=10)
print("B) 1,078 training images, early stopping (patience 10)")
print(f"   stopped after epoch {hist[-1][0]}; kept the weights from epoch {net.best_epoch}")
print(f"   train accuracy {acc(net, X_tr, y_tr):.1f}%   validation accuracy {acc(net, X_val, y_val):.1f}%")
print(f"   test accuracy (used once) {acc(net, X_te, y_te):.1f}%\n")

# 3. Which digits does it mix up?
pred = net.predict(X_te)
wrong = [(int(t), int(p)) for t, p in zip(y_te, pred) if t != p]
print(f"mistakes on the test set: {len(wrong)} of {len(y_te)}")
print("   (true -> predicted):", ", ".join(f"{t}->{p}" for t, p in wrong))

# 4. Save and load the weights (PyTorch: torch.save(model.state_dict(), path))
out = pathlib.Path(__file__).resolve().parent / "digits_net.npz"
np.savez(out, *net.W, *net.b)
z = np.load(out)
net2 = TinyNet([64, 64, 10], task="classification")
net2.W, net2.b = [z["arr_0"], z["arr_1"]], [z["arr_2"], z["arr_3"]]
print(f"\nreloaded from {out.name}: same predictions? {bool((net2.predict(X_te) == pred).all())}")
