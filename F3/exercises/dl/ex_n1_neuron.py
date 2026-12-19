"""N1 · One neuron by hand. Work it out on paper FIRST, then fill in the code to check.
A scooter: age 4 years, 30 (thousand) km, 1 previous owner. Weights: [-0.08, -0.01, -0.05], bias 0.9.
The neuron outputs "keep value" = ReLU(weighted sum)."""
import numpy as np
x = np.array([4, 30, 1])
w = np.array([-0.08, -0.01, -0.05])
b = 0.9
z = None      # TODO: weighted sum (dot product + bias)
out = None    # TODO: ReLU
print("z =", z, " output =", out)
# TODO: try a 12-year-old scooter with 90 (thousand) km and 3 owners. What does ReLU do, and why?
