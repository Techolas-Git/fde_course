"""F3.21 demo: a small neural network on the house prices, trained with the 4-step loop
(forward -> loss -> backward -> step) written out in NumPy. house_nn_torch.py is the same thing in PyTorch."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from common.house_data import load, preprocessor, split
from common.nn_numpy import TinyNet

X, y = load()
X_dev, X_test, y_dev, y_test = split(X, y)
from sklearn.model_selection import train_test_split
X_tr, X_val, y_tr, y_val = train_test_split(X_dev, y_dev, test_size=0.2, random_state=0)  # 307 train, 77 validation
prep = preprocessor().fit(X_tr)              # learn scaling from the training rows only
Xd, Xv, Xt = prep.transform(X_tr), prep.transform(X_val), prep.transform(X_test)
yd, yv = y_tr.to_numpy() / 100, y_val.to_numpy() / 100   # prices in ₹ crore (÷100) so the numbers stay small

net = TinyNet([Xd.shape[1], 32, 16, 1], seed=42)
print(f"inputs per house: {Xd.shape[1]}  (5 numbers + one-hot locality and furnishing)")
print(f"weights to learn: {sum(w.size for w in net.W) + sum(b.size for b in net.b)}")
hist = net.fit(Xd, yd, Xv, yv, epochs=300, lr=0.003, batch_size=32, verbose_every=50)
pred = net.predict(Xt) * 100
best = min(hist, key=lambda h: h[2])
print(f"\nlowest validation loss at epoch {best[0]} ({best[2]:.4f}); after that the network starts memorising")
print(f"Test MAE: ₹{np.mean(np.abs(pred - y_test.to_numpy())):.1f} lakh")
