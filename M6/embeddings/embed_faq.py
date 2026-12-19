"""M6.01 lab: embed 200 FAQ sentences and find each one's 3 nearest neighbours.

Run:  python3 embeddings/embed_faq.py [--model course|openai|bge-m3]
"""
import argparse, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ragkit.embed import get_embedder

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="course")
args = ap.parse_args()

rows = [l.rstrip("\n").split("\t") for l in open("data/faq_200.tsv")]
intents = [r[0] for r in rows]
texts = [r[1] for r in rows]

t0 = time.perf_counter()
emb = get_embedder(args.model, fit_texts=texts)
V = emb.embed(texts)                       # shape (200, dim); every row has length 1
secs = time.perf_counter() - t0
print(f"model: {emb.model_id}   vectors: {V.shape[0]} x {V.shape[1]}   time: {secs:.2f}s")

S = V @ V.T                                # cosine similarity of every pair (rows are length 1)
np.fill_diagonal(S, -1)                    # a sentence is not its own neighbour
top3 = np.argsort(-S, axis=1)[:, :3]

for i in [0, 51, 125, 160]:
    print(f"\nQ: {texts[i]}")
    for j in top3[i]:
        mark = "same intent" if intents[j] == intents[i] else "DIFFERENT"
        print(f"   {S[i, j]:.2f}  {texts[j]}   [{mark}]")

hits = sum(intents[j] == intents[i] for i in range(len(texts)) for j in top3[i])
print(f"\nNeighbours with the same intent: {hits}/{3 * len(texts)} = {hits / (3 * len(texts)):.0%}")
