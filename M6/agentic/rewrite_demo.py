"""M6.09 demo: query rewriting, measured with the M6.06 metrics (hybrid + rerank, top 3).

    python3 agentic/rewrite_demo.py followups   # 10 follow-up questions: raw vs condensed with history
    python3 agentic/rewrite_demo.py manglish    # 6 Manglish/Malayalam questions: raw vs translated for search
    python3 agentic/rewrite_demo.py show        # what each rewriter produces for one question
"""
import json, sys
from agent_setup import build, CUR
from ragkit.metrics import evaluate
from ragkit.rewrite import condense, translate, multi_query, hyde, split
from ragkit.fusion import rrf


def search_fn(r, rr):
    return lambda q: r.search(q, mode="hybrid", k=3, filters=CUR, rerank=rr)


def followups():
    r, emb, rr = build()
    items = json.load(open("data/hr_eval/followups_10.json"))
    s = search_fn(r, rr)
    raw = evaluate(s, items, k=3)
    rew = evaluate(s, [dict(i, q=condense(i["q"], i["history"])) for i in items], k=3)
    print("10 follow-up questions (the earlier question is in the history)\n")
    for i in items[:4]:
        print(f"  {i['history'][-1]}  ->  {i['q']}\n     search: {condense(i['q'], i['history'])}")
    print(f"\n  raw follow-up      hit@3 {raw['hit_rate']:.2f}  MRR {raw['mrr']:.2f}")
    print(f"  condensed          hit@3 {rew['hit_rate']:.2f}  MRR {rew['mrr']:.2f}")
    if rew["misses"]:
        print("  still missed:", "; ".join(rew["misses"]))


def manglish():
    r, emb, rr = build()
    items = json.load(open("data/hr_eval/manglish_6.json"))
    s = search_fn(r, rr)
    raw = evaluate(s, items, k=3)
    tr = evaluate(s, [dict(i, q=translate(i["q"])) for i in items], k=3)
    print("6 questions in Manglish or Malayalam; the documents are in English\n")
    for i in items:
        print(f"  {i['q']}\n     search: {translate(i['q'])}")
    print(f"\n  raw          hit@3 {raw['hit_rate']:.2f}  MRR {raw['mrr']:.2f}")
    print(f"  translated   hit@3 {tr['hit_rate']:.2f}  MRR {tr['mrr']:.2f}")


def show():
    r, emb, rr = build()
    q = "I worked on Sunday. Do I get a day back?"
    print(f"Q: {q}\n")
    print("  multi-query :", multi_query(q))
    print("  HyDE        :", hyde(q))
    print("  split       :", split("Compare leave rules for probation vs permanent staff"))
    print("\n  top 1 for each query (hybrid + rerank):")
    lists = []
    for v in multi_query(q):
        res = r.search(v, mode="hybrid", k=3, filters=CUR, rerank=rr)
        print(f"   {v[:45]:45s} -> {res[0]['doc']} s{res[0]['section_no']} {res[0]['section']}")
        lists.append([c["id"] for c in r.search(v, mode="hybrid", k=10, filters=CUR)])
    print("   RRF over the 3 lists (top 10 each), top 3:")
    for cid, sc in rrf(lists)[:3]:
        c = r.chunks[cid]
        print(f"     {sc:.4f}  {c['doc']} s{c['section_no']} {c['section']}")


if __name__ == "__main__":
    {"followups": followups, "manglish": manglish, "show": show}[sys.argv[1] if sys.argv[1:] else "followups"]()
