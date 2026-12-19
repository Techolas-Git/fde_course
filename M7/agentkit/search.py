"""Offline 'web search' over the course-made pages in data/corpus/pages.json (M7.01 onward).

    search("rooftop solar cost kochi")  -> [{"id": "p02", "title": ..., "url": ..., "snippet": ..., "score": 3.1}, ...]
    read_page("p02")                     -> {"id": ..., "title": ..., "url": ..., "updated": ..., "text": ...}

The pages use real place names but MADE-UP figures (see the "_about" note in the file). A real search API is a
★ extension (decision D3): swap these two functions, keep the same return shapes.
"""
import json
import math
import re
from pathlib import Path

CORPUS = Path(__file__).resolve().parent.parent / "data" / "corpus" / "pages.json"
STOP = set("a an the of for to in on at and or is are was were be it its this that with by from as how what when why "
           "which who do does i my our we you your can should would will worth".split())


def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def _stem(w):
    for suf in ("ing", "ers", "er", "es", "s"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def terms(text):
    return [_stem(w) for w in words(text)]


_pages = None


def pages():
    global _pages
    if _pages is None:
        _pages = json.loads(CORPUS.read_text(encoding="utf-8"))["pages"]
    return _pages


def search(query, k=5):
    """BM25-style keyword search. Returns the top k pages that match at least one word."""
    docs = pages()
    q = terms(query)
    toks = [terms(p["title"] + " " + p["title"] + " " + p["text"]) for p in docs]
    avg = sum(len(t) for t in toks) / len(toks)
    hits = []
    for p, t in zip(docs, toks):
        s = 0.0
        for w in set(q):
            tf = t.count(w)
            if not tf:
                continue
            df = sum(1 for tt in toks if w in tt)
            idf = math.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
            s += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * len(t) / avg))
        if s > 0:
            hits.append({"id": p["id"], "title": p["title"], "url": p["url"], "snippet": p["text"][:90] + "...", "score": round(s, 2)})
    hits.sort(key=lambda h: -h["score"])
    return hits[:k]


def read_page(page_id):
    for p in pages():
        if p["id"] == page_id:
            return dict(p)
    raise KeyError(f"no page with id {page_id!r}")


def useful(hits, floor=3.0, share=0.35):
    """Keep results worth reading: a score of at least 3, and at least 35% of the best one."""
    if not hits:
        return []
    cut = max(floor, share * hits[0]["score"])
    return [h for h in hits if h["score"] >= cut]
