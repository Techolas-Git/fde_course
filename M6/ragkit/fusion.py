"""Reciprocal rank fusion (RRF), M6.07: merge ranked lists from different searches using only the RANKS.

    score(chunk) = sum over lists of 1 / (k + rank in that list)        (k = 60 by convention)

Ranks, not raw scores, because BM25 scores (0-20) and cosine scores (0-1) are on different scales.
A chunk that is near the top of BOTH lists wins; a chunk found by only one list still gets a chance.
"""


def rrf(ranked_lists, k=60, top=None):
    """ranked_lists: lists of ids, best first. Returns [(id, score)] best first."""
    score = {}
    for lst in ranked_lists:
        for rank, cid in enumerate(lst, 1):
            score[cid] = score.get(cid, 0.0) + 1.0 / (k + rank)
    out = sorted(score.items(), key=lambda kv: (-kv[1], kv[0]))
    return out[:top] if top else out
