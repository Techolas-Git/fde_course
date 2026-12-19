"""One retriever that puts M6.06-M6.08 together:

    chunks (with metadata) -> [access filter] -> [metadata filter] -> vector / keyword / hybrid -> [rerank] -> top k

    r = Retriever(chunks, embedder)
    r.search("How many casual leave days?", mode="hybrid", k=5, filters={"status": "current"},
             user=users["anu"], rerank=CourseReranker(emb), pool=50)

Pre-filtering (filter_when="before") searches only the chunks that pass; "after" searches everything and then
throws away what fails (shown in M6.06 to explain why "before" is better).
"""
import numpy as np
from .lexical import BM25
from .fusion import rrf
from .filters import matches
from .access import can_see


class Retriever:
    def __init__(self, chunks, embedder):
        self.chunks = chunks
        self.emb = embedder
        texts = [f"{c['section']}: {c['text']}" for c in chunks]
        self.V = embedder.embed(texts)
        self.bm25 = BM25(texts)

    def _allowed(self, filters, user):
        return [i for i, c in enumerate(self.chunks)
                if (user is None or can_see(c, user)) and matches(c, filters)]

    def rank_vector(self, question, ids):
        s = self.V[ids] @ self.emb.embed([question])[0]
        order = np.argsort(-s)
        return [ids[i] for i in order], {ids[i]: float(s[i]) for i in order}

    def rank_keyword(self, question, ids):
        all_s = self.bm25.scores(question)
        s = [(i, all_s[i]) for i in ids if all_s[i] > 0]
        s.sort(key=lambda x: -x[1])
        return [i for i, _ in s], dict(s)

    def search(self, question, mode="vector", k=5, filters=None, user=None, rerank=None, pool=50,
               filter_when="before"):
        if filter_when == "before":
            ids = self._allowed(filters, user)
        else:
            ids = list(range(len(self.chunks)))
        if not ids:
            return []
        if mode == "vector":
            order, scores = self.rank_vector(question, ids)
        elif mode == "keyword":
            order, scores = self.rank_keyword(question, ids)
        elif mode == "hybrid":
            v, _ = self.rank_vector(question, ids)
            kw, _ = self.rank_keyword(question, ids)
            fused = rrf([v[:pool], kw[:pool]])
            order, scores = [i for i, _ in fused], dict(fused)
        else:
            raise ValueError(mode)
        if filter_when == "after":
            order = order[:pool if rerank else k]           # the normal top-k search, THEN filter
            allowed = set(self._allowed(filters, user))
            order = [i for i in order if i in allowed]
        cands = [dict(self.chunks[i], score=round(scores.get(i, 0.0), 4)) for i in order[:pool if rerank else k]]
        if rerank:
            return rerank.rerank(question, cands, top=k)
        return cands[:k]
