"""M6.06 exercises (starter). Run from the M6 folder: python3 exercises/m6_06_chunking.py

C1  Write your own chunker my_chunker(doc): by section, but split any section longer than MAX characters at a
    sentence boundary, and repeat the section title at the top of every piece. Measure it next to 'structure'.
C2  Parent-child: search the child chunks, but return the PARENT text. Check that hit@3 is the same as
    'parent_child' and print one answer to show the parent is used.
F1  current-version filter: ask 3 questions with and without {"status": "current"}; count how often v3.1 is in the top 3.
★   Try MAX = 200, 400, 800 and plot (or print) hit@3 for each. Where does it stop improving?
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "retrieval"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import corpus, embedder, questions
from ragkit.chunking import sections, chunk_corpus
from ragkit.retriever import Retriever
from ragkit.metrics import evaluate

MAX = 400


def my_chunker(doc):
    chunks = []
    for s in sections(doc):
        # TODO C1: split s["text"] into pieces of at most MAX characters at sentence ends,
        #          each piece starting with f"{doc['title']} - {s['section']}"
        chunks.append({**{k: v for k, v in doc.items() if k != "text"}, "section_no": s["section_no"],
                       "section": s["section"], "text": s["text"], "strategy": "mine"})
    return chunks


if __name__ == "__main__":
    docs, emb, Q = corpus(), embedder(), questions()
    mine = [c for d in docs for c in my_chunker(d)]
    for i, c in enumerate(mine):
        c["id"] = i
    for name, ch in [("structure", chunk_corpus(docs, "structure")), ("mine", mine)]:
        r = Retriever(ch, emb)
        m = evaluate(lambda q: r.search(q, mode="vector", k=3, filters={"status": "current"}), Q, k=3)
        print(f"{name:10s} {len(ch):3d} chunks  hit@3 {m['hit_rate']:.2f}  MRR {m['mrr']:.2f}")
    # TODO C2 and F1 below
