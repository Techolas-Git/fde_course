"""M6.07 demo: keyword vs vector vs hybrid (reciprocal rank fusion), measured.

    python3 retrieval/hybrid_demo.py          # the comparison, split by kind of question
    python3 retrieval/hybrid_demo.py rrf      # reciprocal rank fusion by hand on two short lists
    python3 retrieval/hybrid_demo.py codes    # why vector search misses form codes
"""
import sys
from common import corpus, embedder, questions
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.metrics import evaluate
from ragkit.fusion import rrf

K = 3
CUR = {"status": "current"}


def compare():
    r = Retriever(chunk_corpus(corpus(), "structure"), embedder())
    Q = questions()
    kinds = ["plain", "code", "paraphrase"]
    print(f"structure chunks, top {K}. hit@3 by kind of question (n = questions of that kind)\n")
    print(f"{'search':9s} " + " ".join(f"{k + ' (' + str(sum(q['kind'] == k for q in Q)) + ')':>15s}" for k in kinds)
          + f" {'all hit@3':>10s} {'MRR':>5s}")
    for mode in ["keyword", "vector", "hybrid"]:
        row = []
        for k in kinds:
            sub = [q for q in Q if q["kind"] == k]
            row.append(evaluate(lambda q: r.search(q, mode=mode, k=K, filters=CUR), sub, k=K)["hit_rate"])
        m = evaluate(lambda q: r.search(q, mode=mode, k=K, filters=CUR), Q, k=K)
        print(f"{mode:9s} " + " ".join(f"{x:15.2f}" for x in row) + f" {m['hit_rate']:10.2f} {m['mrr']:5.2f}")
        if m["misses"]:
            print(f"{'':9s} missed: " + "; ".join(m["misses"]))


def by_hand():
    vector = ["leave s1", "leave s4", "wfh s1", "travel s2"]
    keyword = ["leave s2", "leave s1", "payroll s2"]
    print("vector  :", vector)
    print("keyword :", keyword)
    print("\nscore = sum of 1/(60 + rank) over the lists where the chunk appears")
    for cid, s in rrf([vector, keyword]):
        parts = [f"1/(60+{l.index(cid) + 1})" for l in (vector, keyword) if cid in l]
        print(f"  {cid:10s} {' + '.join(parts):22s} = {s:.4f}")


def codes():
    r = Retriever(chunk_corpus(corpus(), "structure"), embedder())
    for q in ["LTA rules?", "What is Form 12B for?"]:
        print(f"Q: {q}")
        for mode in ["vector", "keyword"]:
            top = r.search(q, mode=mode, k=1, filters=CUR)[0]
            print(f"   {mode:7s} top 1: {top['doc']} s{top['section_no']} {top['section']}")


if __name__ == "__main__":
    {"rrf": by_hand, "codes": codes}.get(sys.argv[1] if sys.argv[1:] else "", compare)()
