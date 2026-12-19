"""F3.21: PyTorch basics. Tensors (like NumPy arrays, but they can live on a GPU and remember gradients),
then autograd on one tiny example. Run in Colab or after: pip install torch"""
import numpy as np
import torch

# 1. Tensors vs NumPy arrays
a = np.array([[1.0, 2.0], [3.0, 4.0]])
t = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
print("numpy :", a.shape, a.dtype)
print("torch :", tuple(t.shape), t.dtype)
print("t @ t =", (t @ t).tolist())                 # matrix multiply, same as NumPy's a @ a
print("back to numpy:", t.numpy().sum())

device = "cuda" if torch.cuda.is_available() else "cpu"
print("device:", device)                           # Colab with a GPU prints cuda

# 2. Autograd: PyTorch works out the slopes (gradients) for you
x = torch.tensor(3.0)
w = torch.tensor(2.0, requires_grad=True)          # "learn me"
b = torch.tensor(1.0, requires_grad=True)
y_pred = w * x + b                                 # forward: 2*3 + 1 = 7
loss = (y_pred - 10) ** 2                          # target is 10, so loss = 9
loss.backward()                                    # backward: fills w.grad and b.grad
print(f"y_pred = {y_pred.item()}, loss = {loss.item()}")
print(f"w.grad = {w.grad.item()}, b.grad = {b.grad.item()}")   # both negative: increase w and b
