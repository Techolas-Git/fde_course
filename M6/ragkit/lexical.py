"""Keyword search (M6.07): BM25, the ranking behind most search engines (and close to PostgreSQL full-text ts_rank).

Vector search finds MEANING ("doctor's note" ~ "medical certificate") but often misses EXACT words: form codes
(HR-07, FN-03, 12B), short forms (LTA, PF, 80C), names and numbers. Keyword search finds those exactly.
"""
import math, re
from collections import Counter

STOP = set("a an the is are was were be do does did i me my we our you your it its of to in on at for from with by "
           "how what when where which who can could should would will may and or if then any some much many get have "
           "has had am as this that these those there their not no".split())


def tokens(text):
    """Lower-case words; codes like 'HR-07' become 'hr-07' AND 'hr' + '07', so both 'HR-07' and 'HR 07' match."""
    out = []
    for t in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower()):
        if t in STOP:
            continue
        out.append(t)
        if "-" in t:
            out += [p for p in t.split("-") if p and p not in STOP]
    return out


class BM25:
    def __init__(self, texts, k1=1.4, b=0.75):
        self.docs = [tokens(t) for t in texts]
        self.k1, self.b = k1, b
        self.avg = sum(map(len, self.docs)) / max(1, len(self.docs))
        df = Counter(w for d in self.docs for w in set(d))
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}
        self.tf = [Counter(d) for d in self.docs]

    def scores(self, query):
        q = tokens(query)
        out = []
        for d, tf in zip(self.docs, self.tf):
            s = 0.0
            for w in q:
                if w in tf:
                    f = tf[w]
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(d) / self.avg))
            out.append(s)
        return out
