"""F3.21: one neuron, by hand. A neuron = weighted sum (the dot product from F3.01) + bias, then an activation."""
import numpy as np

# One house: area in 1000 sq ft, bedrooms, distance to the city in km
x = np.array([1.2, 3, 5.0])
w = np.array([40.0, 5.0, -2.0])     # weights: how much each input matters
b = 10.0                            # bias: the starting point

z = np.dot(x, w) + b                # weighted sum
print("weighted sum z =", " + ".join(f"{xi:g}×{wi:g}" for xi, wi in zip(x, w)), f"+ {b:g} = {z:g}")

relu = max(0.0, z)                  # ReLU: keep positives, turn negatives into 0
sigmoid = 1 / (1 + np.exp(-z / 50)) # squashes any number into 0..1
print(f"ReLU(z)       = {relu:g}")
print(f"sigmoid(z/50) = {sigmoid:.3f}")

# Same neuron, a house 30 km away: the weighted sum goes negative and ReLU turns it off
x2 = np.array([0.4, 1, 30.0])
z2 = np.dot(x2, w) + b
print(f"far-away flat: z = {z2:g}, ReLU = {max(0.0, z2):g}")
