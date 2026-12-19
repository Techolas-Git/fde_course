"""B1.02 demo 2: a convolution and max pooling, by hand with NumPy.

A 6x6 greyscale image (0 = dark, 9 = bright) with an edge that moves right lower down. A 3x3 filter that responds to
left-dark / right-bright edges slides over it (stride 1, no padding) -> a 4x4 feature map.
Then 2x2 max pooling keeps the strongest response in each block -> 2x2.
"""
import numpy as np

image = np.array([
    [0, 0, 0, 9, 9, 9],
    [0, 0, 0, 9, 9, 9],
    [0, 0, 0, 9, 9, 9],
    [0, 0, 0, 0, 9, 9],
    [0, 0, 0, 0, 9, 9],
    [0, 0, 0, 0, 0, 9],
])
kernel = np.array([
    [-1, 0, 1],
    [-1, 0, 1],
    [-1, 0, 1],
])


def convolve(img, k):
    kh, kw = k.shape
    out = np.zeros((img.shape[0] - kh + 1, img.shape[1] - kw + 1), dtype=int)
    for r in range(out.shape[0]):
        for c in range(out.shape[1]):
            out[r, c] = (img[r:r + kh, c:c + kw] * k).sum()
    return out


def max_pool(fm, size=2):
    h, w = fm.shape[0] // size, fm.shape[1] // size
    return fm[:h * size, :w * size].reshape(h, size, w, size).max(axis=(1, 3))


fmap = convolve(image, kernel)
pooled = max_pool(fmap)
print("feature map (4x4):")
print(fmap)
print("after 2x2 max pooling (2x2):")
print(pooled)
print(f"weights in this filter: {kernel.size} (shared across every position)")
print(f"weights a dense layer would need for 36 inputs -> 16 outputs: {36 * 16}")
