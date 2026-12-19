"""Practice (M6.19): keyword vs vector vs hybrid search on 20 traveller searches, measured.

Half the searches are EXACT (a fare, a phone number, a dish's name, a place name); half are about MEANING
(described in other words). Which search wins which half, and does hybrid get the best of both?

  python3 practice/search_compare.py            # the table
  python3 practice/search_compare.py --each     # which search found each one (top 3)
  python3 practice/search_compare.py --embedder bge-m3     # on a lab PC with the open model (VERIFY)

The course embedder learns from the words in these notes only, so it cannot know that 'a dip' means swimming or
'dance drama with painted faces' means Kathakali. Run it again with a real meaning model and compare.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "city_guide"))
from common import corpus, embedder
from ragkit.embed import get_embedder
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.metrics import evaluate, first_rank

QS = json.load(open(os.path.join(HERE, "..", "data", "practice", "search_20.json")))
MODES = ["keyword", "vector", "hybrid"]

if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--embedder") + 1] if "--embedder" in sys.argv else None
    r = Retriever(chunk_corpus(corpus(), "structure"), get_embedder(name) if name else embedder())
    print(f"{len(QS)} searches on the Kochi notes (structure chunks), top 3 results\n")
    print(f"{'search':8} {'exact hit@3':>12} {'meaning hit@3':>14} {'all hit@3':>10} {'MRR':>5}")
    for mode in MODES:
        out = {}
        for t in ["exact", "meaning", None]:
            qs = [q for q in QS if t is None or q["type"] == t]
            out[t] = evaluate(lambda q: r.search(q, mode=mode, k=3), qs, k=3)
        print(f"{mode:8} {out['exact']['hit_rate']:12.2f} {out['meaning']['hit_rate']:14.2f} "
              f"{out[None]['hit_rate']:10.2f} {out[None]['mrr']:5.2f}")
    if "--each" in sys.argv:
        print(f"\n{'type':8} {'search':62} " + " ".join(f"{m[:3]:>4}" for m in MODES))
        for q in QS:
            ranks = []
            for mode in MODES:
                n = first_rank(r.search(q["q"], mode=mode, k=3), q)
                ranks.append(f"{n:>4}" if n else "   -")
            print(f"{q['type']:8} {q['q'][:62]:62} " + " ".join(ranks))
        print("\n(number = the rank where the right section came back; - = not in the top 3)")
