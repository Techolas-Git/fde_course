"""M6.06 demo: four chunking strategies on the same HR documents, MEASURED on the 20-question retrieval set.

    python3 retrieval/chunking_demo.py            # the comparison table
    python3 retrieval/chunking_demo.py show       # what a fixed-size chunk does to a table; parent-child in action
"""
import sys
from common import corpus, embedder, questions
from ragkit.chunking import chunk_corpus, STRATEGIES
from ragkit.retriever import Retriever
from ragkit.metrics import evaluate

K = 3


def compare():
    docs, emb, Q = corpus(), embedder(), questions()
    print(f"20 questions, top {K}, current documents only. Same embedder and same questions for every strategy.\n")
    print(f"{'strategy':13s} {'chunks':>6s} {'avg chars':>9s} | {'vector hit@3':>12s} {'MRR':>5s} | {'keyword hit@3':>13s} {'MRR':>5s}")
    for name in STRATEGIES:
        ch = chunk_corpus(docs, name)
        r = Retriever(ch, emb)
        m = evaluate(lambda q: r.search(q, mode="vector", k=K, filters={"status": "current"}), Q, k=K)
        kw = evaluate(lambda q: r.search(q, mode="keyword", k=K, filters={"status": "current"}), Q, k=K)
        avg = sum(len(c["text"]) for c in ch) / len(ch)
        print(f"{name:13s} {len(ch):6d} {avg:9.0f} | {m['hit_rate']:12.2f} {m['mrr']:5.2f} | {kw['hit_rate']:13.2f} {kw['mrr']:5.2f}")
    print("\nA hit = the right document AND the right section in the top 3.")


def show():
    docs = corpus()
    leave = [d for d in docs if d["doc"] == "leave_policy_v3.2.md"][0]
    print("FIXED (300 characters): the leave table is cut in the middle")
    for c in STRATEGIES["fixed"](leave)[:3]:
        print(f"  [{c['section']}] {c['text'][:150]}...")
    print("\nSTRUCTURE: section 1 stays whole, table included")
    c = STRATEGIES["structure"](leave)[1]
    print("  " + c["text"].replace("\n", "\n  ")[:520])
    print("\nPARENT-CHILD: search the small child, answer with the whole parent section")
    pc = [c for c in STRATEGIES["parent_child"](leave) if "certificate" in c["text"]][0]
    print(f"  child : {pc['text'][:120]}")
    print(f"  parent: {pc['parent_text'][:200].replace(chr(10), ' / ')}...")


if __name__ == "__main__":
    show() if sys.argv[1:] == ["show"] else compare()
