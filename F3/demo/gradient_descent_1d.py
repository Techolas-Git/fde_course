"""F3.21: gradient descent on one variable. Loss(w) = (w - 3)^2 + 1, lowest at w = 3.
The gradient (slope) is 2(w - 3). Each step: w = w - learning_rate * slope."""

def loss(w):
    return (w - 3) ** 2 + 1

def slope(w):
    return 2 * (w - 3)

for lr in (0.1, 0.5, 1.1):
    w = -4.0
    print(f"learning rate {lr}")
    for step in range(1, 9):
        w = w - lr * slope(w)
        if step in (1, 2, 3, 8):
            print(f"  step {step}: w = {w:8.3f}   loss = {loss(w):10.3f}")
    print()
