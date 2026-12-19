"""F3.22 lab in PyTorch: Dataset, DataLoader, train/validation, dropout, early stopping, save/load.
Same digits and split as digits_numpy.py. Run in Colab or after: pip install torch"""
import numpy as np
import torch
from torch import nn
from torch.utils.data import Dataset, DataLoader
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

torch.manual_seed(1)
device = "cuda" if torch.cuda.is_available() else "cpu"
d = load_digits()
X, y = d.data / 16.0, d.target
X_tr, X_rest, y_tr, y_rest = train_test_split(X, y, test_size=0.4, random_state=42, stratify=y)
X_val, X_te, y_val, y_te = train_test_split(X_rest, y_rest, test_size=0.5, random_state=42, stratify=y_rest)


class DigitsData(Dataset):
    """A Dataset answers two questions: how many items? and: give me item number i."""
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        return self.X[i], self.y[i]


train_dl = DataLoader(DigitsData(X_tr, y_tr), batch_size=32, shuffle=True)   # shuffles and makes batches
val_dl = DataLoader(DigitsData(X_val, y_val), batch_size=256)

model = nn.Sequential(nn.Linear(64, 64), nn.ReLU(), nn.Dropout(0.2), nn.Linear(64, 10)).to(device)
loss_fn = nn.CrossEntropyLoss()
opt = torch.optim.Adam(model.parameters(), lr=0.003)


def evaluate(dl):
    model.eval()                                     # turns dropout OFF
    total, correct, loss_sum = 0, 0, 0.0
    with torch.no_grad():
        for xb, yb in dl:
            xb, yb = xb.to(device), yb.to(device)
            out = model(xb)
            loss_sum += loss_fn(out, yb).item() * len(yb)
            correct += (out.argmax(1) == yb).sum().item()
            total += len(yb)
    model.train()                                    # dropout back ON for training
    return loss_sum / total, correct / total * 100


best, wait, patience = float("inf"), 0, 10
for epoch in range(1, 201):
    for xb, yb in train_dl:
        xb, yb = xb.to(device), yb.to(device)        # same device as the model!
        loss = loss_fn(model(xb), yb)
        opt.zero_grad(); loss.backward(); opt.step()
    val_loss, val_acc = evaluate(val_dl)
    if val_loss < best:
        best, wait = val_loss, 0
        torch.save(model.state_dict(), "digits_best.pt")   # keep the best weights
    else:
        wait += 1
        if wait >= patience:
            print(f"early stop at epoch {epoch}")
            break

model.load_state_dict(torch.load("digits_best.pt"))
print(f"validation accuracy {evaluate(val_dl)[1]:.1f}%")
print(f"test accuracy (used once) {evaluate(DataLoader(DigitsData(X_te, y_te), batch_size=256))[1]:.1f}%")
