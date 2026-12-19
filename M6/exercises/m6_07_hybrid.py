"""M6.07 exercises (starter). Run from the M6 folder: python3 exercises/m6_07_hybrid.py

H1  Write 5 questions where keyword search beats vector search, and 5 where vector beats keyword
    (put them in KEYWORD_WINS / VECTOR_WINS with the right doc and section). Run to check you are right.
R1  Rerank before/after on the 20 questions: print hit@1, hit@3 and milliseconds per question for both.
★   Change the RRF constant k (10, 60, 200). Does the ranking change? Why does 60 work well?
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "retrieval"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import corpus, embedder, questions
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.metrics import evaluate
from ragkit.rerank import CourseReranker

KEYWORD_WINS = [  # TODO: 5 of your own, e.g.
    {"q": "Form ENG-04", "doc": "engineering_oncall_allowance.md", "section": 3},
]
VECTOR_WINS = [   # TODO: 5 of your own, e.g.
    {"q": "Do I get paid extra for being on standby at the weekend?", "doc": "engineering_oncall_allowance.md", "section": 2},
]

if __name__ == "__main__":
    r = Retriever(chunk_corpus(corpus(), "structure"), embedder())
    for name, qs in [("keyword wins", KEYWORD_WINS), ("vector wins", VECTOR_WINS)]:
        for mode in ["keyword", "vector", "hybrid"]:
            m = evaluate(lambda q: r.search(q, mode=mode, k=3), qs, k=3)
            print(f"{name:13s} {mode:8s} hit@3 {m['hit_rate']:.2f}")
    # TODO R1
