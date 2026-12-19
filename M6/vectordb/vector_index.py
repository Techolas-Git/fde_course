"""M6.01: why vector databases need an index. Brute force vs an IVF index, on 100,000 random 128-number vectors.

IVF (inverted file) = group the vectors into clusters first; at search time, look only in the few clusters
closest to the question. HNSW (what pgvector and Qdrant use by default) is a different trick, a graph of
"neighbour" links you hop along, but the trade-off is the same: much faster, and sometimes misses a true neighbour.

Run:  python3 vectordb/vector_index.py
"""
import time
import numpy as np
from sklearn.cluster import MiniBatchKMeans

rng = np.random.default_rng(22)
N, D, Q, K = 100_000, 128, 200, 10
centres = rng.normal(size=(300, D))
X = centres[rng.integers(0, 300, N)] + 1.1 * rng.normal(size=(N, D))      # clustered, like real embeddings
X = (X / np.linalg.norm(X, axis=1, keepdims=True)).astype(np.float32)
qs = X[rng.choice(N, Q, replace=False)] + 0.3 * rng.normal(size=(Q, D)).astype(np.float32)
qs /= np.linalg.norm(qs, axis=1, keepdims=True)

# 1. Brute force: compare the question with every vector
t0 = time.perf_counter()
truth = [np.argpartition(-(X @ q), K)[:K] for q in qs]
brute_ms = (time.perf_counter() - t0) / Q * 1000
print(f"Brute force: {N:,} comparisons per question, {brute_ms:.2f} ms per question, recall 100%")

# 2. Build an IVF index: 256 clusters
t0 = time.perf_counter()
km = MiniBatchKMeans(n_clusters=256, random_state=22, batch_size=4096, n_init=3).fit(X)
lists = [np.where(km.labels_ == c)[0] for c in range(256)]
print(f"Index build (256 clusters): {time.perf_counter() - t0:.1f} s, done once")

for nprobe in (1, 4, 16, 64):
    t0 = time.perf_counter()
    rec, compared = 0, 0
    for q, tr in zip(qs, truth):
        near = np.argsort(-(km.cluster_centers_ @ q))[:nprobe]
        cand = np.concatenate([lists[c] for c in near])
        compared += len(cand)
        top = cand[np.argpartition(-(X[cand] @ q), min(K, len(cand) - 1))[:K]]
        rec += len(set(top) & set(tr)) / K
    ms = (time.perf_counter() - t0) / Q * 1000
    print(f"IVF, search {nprobe:2d} clusters: ~{compared // Q:6,} comparisons, {ms:.2f} ms per question, "
          f"recall@10 {rec / Q:.0%}, {brute_ms / ms:.1f}x faster")
