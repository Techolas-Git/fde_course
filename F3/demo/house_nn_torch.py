"""F3.21 demo: the house price network in PyTorch. Same data, split and size as house_nn_numpy_loop.py.
Run in Colab or after: pip install torch"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import torch
from torch import nn
from sklearn.model_selection import train_test_split
from common.house_data import load, preprocessor, split

torch.manual_seed(42)
X, y = load()
X_dev, X_test, y_dev, y_test = split(X, y)
X_tr, X_val, y_tr, y_val = train_test_split(X_dev, y_dev, test_size=0.2, random_state=0)
prep = preprocessor().fit(X_tr)
to_t = lambda a: torch.tensor(np.asarray(a), dtype=torch.float32)
Xtr, Xval, Xte = to_t(prep.transform(X_tr)), to_t(prep.transform(X_val)), to_t(prep.transform(X_test))
ytr, yval = to_t(y_tr / 100).unsqueeze(1), to_t(y_val / 100).unsqueeze(1)   # ₹ crore, shape (n, 1)


class HouseNet(nn.Module):
    def __init__(self, n_in):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(n_in, 32), nn.ReLU(),     # layer 1: 32 neurons
            nn.Linear(32, 16), nn.ReLU(),       # layer 2: 16 neurons
            nn.Linear(16, 1),                   # output: one number, the price
        )

    def forward(self, x):
        return self.layers(x)


model = HouseNet(Xtr.shape[1])
loss_fn = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.003)
print("weights to learn:", sum(p.numel() for p in model.parameters()))

for epoch in range(1, 301):
    perm = torch.randperm(len(Xtr))
    for i in range(0, len(Xtr), 32):                 # mini-batches of 32 houses
        idx = perm[i:i + 32]
        pred = model(Xtr[idx])                       # 1. forward
        loss = loss_fn(pred, ytr[idx])               # 2. loss
        optimizer.zero_grad()                        #    clear old gradients
        loss.backward()                              # 3. backward
        optimizer.step()                             # 4. step
    if epoch == 1 or epoch % 50 == 0:
        model.eval()
        with torch.no_grad():
            tr, va = loss_fn(model(Xtr), ytr).item(), loss_fn(model(Xval), yval).item()
        model.train()
        print(f"epoch {epoch:>4}  train loss {tr:.3f}  val loss {va:.3f}")

model.eval()
with torch.no_grad():
    pred = model(Xte).squeeze(1).numpy() * 100
print(f"Test MAE: ₹{np.mean(np.abs(pred - y_test.to_numpy())):.1f} lakh")
