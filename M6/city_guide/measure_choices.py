"""Measure your retrieval choices BEFORE you write them in the design doc (M6.11).

A design doc that says "we use hybrid search" is an opinion. One that says "hybrid found the right section for
18 of 20 traveller questions, vector alone 14" is a decision the founder can trust. This script runs the
M6.06-M6.07 comparisons on the city corpus and the 20-question retrieval check, and prints a table to paste in.

  python3 city_guide/measure_choices.py
"""
import time
from common import corpus, embedder, load
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.rerank import CourseReranker
from ragkit.metrics import evaluate

QS = load("retrieval_20.json")


def run():
    emb = embedder()
    docs = corpus()
    rows = []
    for strategy in ["fixed", "structure"]:
        r = Retriever(chunk_corpus(docs, strategy), emb)
        for mode in ["vector", "keyword", "hybrid"]:
            m = evaluate(lambda q: r.search(q, mode=mode, k=3), QS, k=3)
            rows.append((strategy, mode, "no", m, None))
        rr = CourseReranker(emb)
        t0 = time.perf_counter()
        m = evaluate(lambda q: r.search(q, mode="hybrid", k=3, rerank=rr, pool=20), QS, k=3)
        rows.append((strategy, "hybrid", "yes", m, (time.perf_counter() - t0) / len(QS) * 1000))
    print(f"Retrieval check: {len(QS)} traveller questions, right section marked, top 3 results\n")
    print(f"{'chunks':10} {'search':8} {'rerank':6} {'hit@3':>6} {'MRR':>5}  misses")
    for strategy, mode, rk, m, ms in rows:
        extra = f"  (+{ms:.0f} ms per question)" if ms else ""
        print(f"{strategy:10} {mode:8} {rk:6} {m['hit_rate']:6.2f} {m['mrr']:5.2f}  {len(m['misses'])}{extra}")
    best = max(rows, key=lambda x: (x[3]["hit_rate"], x[3]["mrr"]))
    print(f"\nBest: {best[0]} chunks + {best[1]} search, rerank {best[2]} (hit@3 {best[3]['hit_rate']:.2f}).")
    print("Still missed:", "; ".join(best[3]["misses"]) or "none")


if __name__ == "__main__":
    run()
