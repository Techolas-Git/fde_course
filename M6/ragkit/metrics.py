"""Retrieval metrics (M6.06). A hit is a result from the right document AND the right section.

  hit rate at k  - share of questions with at least one right result in the top k
  recall at k    - share of ALL the right sections found in the top k (same as hit rate when there is one right section)
  MRR            - mean reciprocal rank: 1/rank of the first right result (1 = first place, 0.5 = second, 0 = not found)
"""


def is_hit(result, gold):
    golds = gold if isinstance(gold, list) else [gold]
    return any(result["doc"] == g["doc"] and result["section_no"] == g["section"] for g in golds)


def first_rank(results, gold):
    for i, r in enumerate(results, 1):
        if is_hit(r, gold):
            return i
    return None


def evaluate(search, questions, k=5):
    """search(question) -> ranked list of chunks. questions: [{"q", "doc", "section"}]. Returns the three metrics + misses."""
    hits = rr = rec = 0
    misses = []
    for item in questions:
        gold = item.get("gold") or {"doc": item["doc"], "section": item["section"]}
        golds = gold if isinstance(gold, list) else [gold]
        res = search(item["q"])[:k]
        rank = first_rank(res, golds)
        hits += rank is not None
        rr += 1 / rank if rank else 0
        found = {(g["doc"], g["section"]) for g in golds if any(is_hit(r, g) for r in res)}
        rec += len(found) / len(golds)
        if rank is None:
            misses.append(item["q"])
    n = len(questions)
    return {"hit_rate": hits / n, "recall": rec / n, "mrr": rr / n, "misses": misses}


def fmt(m):
    return f"hit@k {m['hit_rate']:.2f}  recall@k {m['recall']:.2f}  MRR {m['mrr']:.2f}"
