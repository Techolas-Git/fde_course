"""Reranking (M6.07): a slower, more careful scorer re-orders the top results of a fast search.

The funnel: retrieve ~50 cheaply (vector + keyword) -> rerank those 50 -> keep the best 5 for the LLM.

An embedding model reads the question and the chunk SEPARATELY and compares two vectors.
A reranker (a "cross-encoder") reads question and chunk TOGETHER, so it can see that "bike" in the
question matches "two-wheeler" right next to "per km" in the chunk. Better order, but it must run once per
(question, chunk) pair, so it is too slow to run on every chunk in the store.

Rerankers here, all with the same interface  rerank(question, chunks, top) -> chunks with "rerank_score":
  course - CourseReranker: a small hand-made scorer that reads question and chunk together
           (word and synonym matches, phrase matches, numbers, best-sentence similarity). Offline, no download.
           It is a teaching stand-in, not a trained model.
  bge    - BAAI/bge-reranker-v2-m3: open, multilingual, Apache-2.0, 568M parameters, ~2.3 GB download
           (pip install sentence-transformers). Runs on CPU, faster on a GPU.
  cohere / voyage - hosted rerank APIs (need a key). Prices checked 17 Dec 2026: see notes.
"""
import os, re, time
import numpy as np
from .lexical import tokens

# A few synonyms the course reranker knows (a trained model learns thousands of these)
SYN = {"bike": ["two-wheeler", "two", "wheeler"], "scooter": ["two-wheeler"], "doctor": ["medical", "registered"],
       "sick": ["sick", "medical"], "certificate": ["certificate"], "pay": ["paid", "salary", "reimbursed"], "lunch": ["meal", "canteen"],
       "lost": ["lost", "report"], "fines": ["fines", "fine"], "km": ["km"], "boss": ["manager"], "join": ["joined", "joining"],
       "answer": ["respond", "reply"], "laptop": ["laptop"], "shuttle": ["shuttle"], "portal": ["people", "hub"],
       "challan": ["fines", "traffic"], "speeding": ["traffic", "fines"], "food": ["meal", "canteen", "lunch"],
       "stolen": ["lost"], "unwell": ["sick"], "trial": ["probation"], "holiday": ["leave"], "replied": ["respond"], "cost": ["rs"], "price": ["rs"]}


class CourseReranker:
    name = "course"

    def __init__(self, embedder=None):
        self.emb = embedder

    def score(self, question, text):
        q = tokens(question)
        t = tokens(text)
        tset = set(t)
        stems = {w[:5] for w in tset}
        s = 0.0
        for w in q:
            if w in tset:
                s += 1.0
            elif w[:5] in stems:
                s += 0.6
            elif any(x in tset for x in SYN.get(w, [])):
                s += 0.8
        # phrase bonus: consecutive question words that also appear together in the chunk
        tl = " ".join(t)
        s += 0.7 * sum(1 for a, b in zip(q, q[1:]) if f"{a} {b}" in tl)
        # numbers in the question that appear in the chunk
        s += 0.5 * sum(1 for n in re.findall(r"\d+", question) if n in text)
        s = s / (1 + 0.15 * len(q))
        if self.emb is not None:      # best single sentence, by meaning
            sents = [x for x in re.split(r"(?<=[.!?])\s+|\n", text) if len(x) > 20] or [text]
            v = self.emb.embed(sents) @ self.emb.embed([question])[0]
            s += 0.5 * float(np.max(v))
        return s

    def rerank(self, question, chunks, top=5):
        out = [dict(c, rerank_score=round(self.score(question, c.get("parent_text") or c["text"]), 3)) for c in chunks]
        return sorted(out, key=lambda c: -c["rerank_score"])[:top]


class BgeReranker:
    name = "bge-reranker-v2-m3"

    def __init__(self, model="BAAI/bge-reranker-v2-m3"):
        from sentence_transformers import CrossEncoder
        self.m = CrossEncoder(model, max_length=512)

    def rerank(self, question, chunks, top=5):
        scores = self.m.predict([(question, c.get("parent_text") or c["text"]) for c in chunks])
        out = [dict(c, rerank_score=float(s)) for c, s in zip(chunks, scores)]
        return sorted(out, key=lambda c: -c["rerank_score"])[:top]


class HostedReranker:
    """Cohere (/v2/rerank) or Voyage (/v1/rerank). Both return the input indices with a relevance score."""

    def __init__(self, provider="cohere", model=None):
        self.provider = provider
        self.model = model or {"cohere": "rerank-v4.0-fast", "voyage": "rerank-2.5-lite"}[provider]
        self.name = f"{provider}:{self.model}"

    def rerank(self, question, chunks, top=5):
        import requests
        docs = [c.get("parent_text") or c["text"] for c in chunks]
        if self.provider == "cohere":
            r = requests.post("https://api.cohere.com/v2/rerank", timeout=30,
                              headers={"Authorization": f"Bearer {os.environ['COHERE_API_KEY']}"},
                              json={"model": self.model, "query": question, "documents": docs, "top_n": top})
            r.raise_for_status()
            res = [(x["index"], x["relevance_score"]) for x in r.json()["results"]]
        else:
            r = requests.post("https://api.voyageai.com/v1/rerank", timeout=30,
                              headers={"Authorization": f"Bearer {os.environ['VOYAGE_API_KEY']}"},
                              json={"model": self.model, "query": question, "documents": docs, "top_k": top})
            r.raise_for_status()
            res = [(x["index"], x["relevance_score"]) for x in r.json()["data"]]
        return [dict(chunks[i], rerank_score=s) for i, s in res]


def get_reranker(name="course", embedder=None):
    if name == "course":
        return CourseReranker(embedder)
    if name == "bge":
        return BgeReranker()
    if name in ("cohere", "voyage"):
        return HostedReranker(name)
    raise ValueError(name)


def timed(fn, *a, **k):
    t = time.perf_counter()
    out = fn(*a, **k)
    return out, (time.perf_counter() - t) * 1000
