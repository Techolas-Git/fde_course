"""Checks the numbers in pytorch_basics_torch.py by hand (chain rule) and by a tiny nudge (finite difference)."""
x, w, b, target = 3.0, 2.0, 1.0, 10.0
y = w * x + b
loss = (y - target) ** 2
dw = 2 * (y - target) * x
db = 2 * (y - target) * 1
h = 1e-6
dw_num = (((w + h) * x + b - target) ** 2 - loss) / h
db_num = ((w * x + b + h - target) ** 2 - loss) / h
print(f"y_pred = {y}, loss = {loss}")
print(f"by the chain rule:   dloss/dw = {dw}, dloss/db = {db}")
print(f"by nudging (h=1e-6): dloss/dw = {dw_num:.3f}, dloss/db = {db_num:.3f}")
