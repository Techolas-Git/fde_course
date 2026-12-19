"""M6.07 demo: reranking. Retrieve 50 with hybrid search -> rerank -> keep the top 3. Measured, with time and cost.

    python3 retrieval/rerank_demo.py            # hit@1, hit@3, MRR and time, before and after reranking
    python3 retrieval/rerank_demo.py one        # one question, before and after
    python3 retrieval/rerank_demo.py cost       # what a hosted reranker would cost per month (Rs)

    --reranker bge | cohere | voyage   to try a real model (needs sentence-transformers, or an API key)
"""
import argparse, time
from common import corpus, embedder, questions
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.metrics import evaluate
from ragkit.rerank import get_reranker

CUR = {"status": "current"}
USD_INR = 93


def timed_eval(fn, Q, k):
    t = time.perf_counter()
    m = evaluate(fn, Q, k=k)
    return m, (time.perf_counter() - t) * 1000 / len(Q)


def compare(name):
    emb = embedder()
    r = Retriever(chunk_corpus(corpus(), "structure"), emb)
    rr = get_reranker(name, emb)
    Q = questions()
    print(f"structure chunks, hybrid search over the 20 questions. Reranker: {rr.name}\n")
    print(f"{'pipeline':26s} {'hit@1':>6s} {'hit@3':>6s} {'MRR':>5s} {'ms/question':>12s}")
    for label, kw in [("hybrid, top 3", {}), ("hybrid 50 -> rerank -> 3", {"rerank": rr, "pool": 50})]:
        m1, _ = timed_eval(lambda q: r.search(q, mode="hybrid", k=3, filters=CUR, **kw), Q, 1)
        m3, ms = timed_eval(lambda q: r.search(q, mode="hybrid", k=3, filters=CUR, **kw), Q, 3)
        print(f"{label:26s} {m1['hit_rate']:6.2f} {m3['hit_rate']:6.2f} {m3['mrr']:5.2f} {ms:12.1f}")
        if m3["misses"]:
            print(f"{'':26s} missed: " + "; ".join(m3["misses"]))
    print("\nTimes are on this machine with the course reranker. A real cross-encoder on a laptop CPU is much slower")
    print("per question (it runs a transformer once per candidate): measure it with --reranker bge.")


def one(name):
    emb = embedder()
    r = Retriever(chunk_corpus(corpus(), "structure"), emb)
    rr = get_reranker(name, emb)
    q = "Will the company pay my speeding challan?"
    print(f"Q: {q}\n\n hybrid, top 3:")
    for c in r.search(q, mode="hybrid", k=3, filters=CUR):
        print(f"   {c['doc']:24s} s{c['section_no']} {c['section']}")
    print(f"\n hybrid 50 -> {rr.name} -> top 3:")
    for c in r.search(q, mode="hybrid", k=3, filters=CUR, rerank=rr, pool=50):
        print(f"   {c['rerank_score']:6.2f}  {c['doc']:24s} s{c['section_no']} {c['section']}")


def cost():
    chunk_tokens, query_tokens, pool = 160, 20, 50
    tokens = pool * (chunk_tokens + query_tokens)          # each candidate is sent with the question
    print(f"one question = {pool} candidates x ({chunk_tokens} + {query_tokens}) tokens = {tokens:,} tokens\n")
    print(f"{'hosted reranker (price checked 17 Dec 2026)':46s} {'Rs per question':>15s} {'Rs / month at 10,000 q':>23s}")
    for name, usd_per_m in [("Voyage rerank-2.5-lite  ($0.02 / 1M tokens)", 0.02),
                            ("Voyage rerank-2.5       ($0.05 / 1M tokens)", 0.05)]:
        per_q = tokens / 1e6 * usd_per_m * USD_INR
        print(f"{name:46s} {per_q:15.4f} {per_q * 10000:23.0f}")
    per_q = 2.00 / 1000 * USD_INR
    print(f"{'Cohere Rerank v3.5 / 4 Fast ($2 / 1,000 searches)':46s} {per_q:15.4f} {per_q * 10000:23.0f}")
    print("\nOpen model (bge-reranker-v2-m3 on your own machine): no per-question fee, but you pay for the computer")
    print("and every question waits for 50 model runs. Rerank only the top 50, never the whole store.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="compare", choices=["compare", "one", "cost"])
    ap.add_argument("--reranker", default="course")
    a = ap.parse_args()
    {"compare": lambda: compare(a.reranker), "one": lambda: one(a.reranker), "cost": cost}[a.cmd]()
