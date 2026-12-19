"""Keyword search (BM25, from M6.07) with the permission filter INSIDE the search (M6.08): a user never gets a
chunk their groups can't see, whatever the question or the model says."""
import math
import re
from collections import Counter

STOP = set("a an the is are was were be do does did i me my we our you your it its of to in on at for from with by "
           "how what when where which who can could should would will may and or if then any some much many get have "
           "has had am as this that these those there their not no".split())


def tokens(text):
    out = []
    for t in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower()):
        if t not in STOP:
            out.append(t)
            if "-" in t:
                out += [p for p in t.split("-") if p and p not in STOP]
    return out


class Index:
    def __init__(self, chunks, k1=1.4, b=0.75):
        self.chunks = chunks
        self.docs = [tokens(c["title"] + " " + c["section"] + " " + c["text"]) for c in chunks]
        self.tf = [Counter(d) for d in self.docs]
        self.avg = sum(map(len, self.docs)) / max(1, len(self.docs))
        df = Counter(w for d in self.docs for w in set(d))
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}
        self.k1, self.b = k1, b

    def search(self, query, groups, k=3):
        q = tokens(query)
        scored = []
        for i, (c, tf, d) in enumerate(zip(self.chunks, self.tf, self.docs)):
            if not set(c["access"]) & set(groups):
                continue                      # the lock: filtered before scoring, before the model
            s = sum(self.idf[w] * tf[w] * (self.k1 + 1) / (tf[w] + self.k1 * (1 - self.b + self.b * len(d) / self.avg))
                    for w in q if w in tf)
            if s > 0:
                scored.append((s, i))
        scored.sort(reverse=True)
        return [dict(self.chunks[i], score=round(s, 2)) for s, i in scored[:k]]
