"""B1.02 demo 1: one neuron, backpropagation in numbers, and SGD vs Adam.

Part 1: a single neuron (sigmoid) on one example. We compute the loss, the gradient
(backpropagation = the chain rule applied from the loss backwards), and take one step.
Part 2: minimise a stretched bowl-shaped loss with plain gradient descent and with Adam.
Adam adapts the step size per weight, so it copes better when one direction is much steeper.
"""
import numpy as np

print("PART 1 · One neuron, one backprop step")
x = np.array([1.0, 2.0])     # inputs
w = np.array([0.5, -0.3])    # weights
b = 0.1
y = 1.0                      # the right answer

z = w @ x + b
a = 1 / (1 + np.exp(-z))                 # sigmoid activation
loss = -(y * np.log(a) + (1 - y) * np.log(1 - a))
dz = a - y                               # dLoss/dz for sigmoid + log loss
dw, db = dz * x, dz
lr = 0.5
w2, b2 = w - lr * dw, b - lr * db
a2 = 1 / (1 + np.exp(-(w2 @ x + b2)))
print(f"before: output {a:.3f}, loss {loss:.3f}")
print(f"gradient dw = {np.round(dw, 3)}, db = {db:.3f}")
print(f"after one step: output {a2:.3f}, loss {-(np.log(a2)):.3f}")

print()
print("PART 2 · SGD vs Adam on loss = 0.5*(10*w1^2 + 0.1*w2^2)")
def grad(w):
    return np.array([10 * w[0], 0.1 * w[1]])
def loss_fn(w):
    return 0.5 * (10 * w[0] ** 2 + 0.1 * w[1] ** 2)

start = np.array([1.0, 1.0])
w_sgd = start.copy()
for _ in range(100):
    w_sgd -= 0.15 * grad(w_sgd)              # bigger than 0.2 makes w1 blow up

w_adam, m, v = start.copy(), np.zeros(2), np.zeros(2)
b1, b2, eps, lr = 0.9, 0.999, 1e-8, 0.1
for t in range(1, 101):
    g = grad(w_adam)
    m = b1 * m + (1 - b1) * g
    v = b2 * v + (1 - b2) * g * g
    mh, vh = m / (1 - b1 ** t), v / (1 - b2 ** t)
    w_adam -= lr * mh / (np.sqrt(vh) + eps)

print(f"after 100 steps  SGD : w = {np.round(w_sgd, 3)}, loss {loss_fn(w_sgd):.4f}")
print(f"after 100 steps  Adam: w = {np.round(w_adam, 3)}, loss {loss_fn(w_adam):.4f}")
