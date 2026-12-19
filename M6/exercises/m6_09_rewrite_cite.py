"""M6.09 exercises (starter). Run from the M6 folder: python3 exercises/m6_09_rewrite_cite.py

Q1  Write 10 follow-up questions of your own in MY_FOLLOWUPS (history + follow-up + right doc/section).
    Measure hit@3 raw vs condense(). Which ones does the course stand-in get wrong? Write CONDENSE_PROMPT
    output by hand for those: what would a real model send to search?
Q2  Translate 3 Manglish questions of your own with translate(); measure before/after.
Q4  Check 20 answers' citations (agentic/citations_demo.py check does it for the course set): which claims
    are NOT_SUPPORTED or PARTLY, and why?
Q5  Make the assistant refuse: find 3 questions the HR documents can't answer and check each one is refused.
Q6  Two sources disagree: ask 2 questions without the status filter and show the conflict note.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "retrieval"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import corpus, embedder
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.rerank import CourseReranker
from ragkit.metrics import evaluate
from ragkit.rewrite import condense

MY_FOLLOWUPS = [  # TODO: 10 of your own
    {"history": ["How much is the daily allowance in Kochi?"], "q": "and in Mumbai?", "doc": "travel_policy_v3.2.md", "section": 2},
]

if __name__ == "__main__":
    emb = embedder()
    r, rr = Retriever(chunk_corpus(corpus(), "structure"), emb), CourseReranker(emb)
    s = lambda q: r.search(q, mode="hybrid", k=3, filters={"status": "current"}, rerank=rr)
    raw = evaluate(s, MY_FOLLOWUPS, k=3)
    rew = evaluate(s, [dict(i, q=condense(i["q"], i["history"])) for i in MY_FOLLOWUPS], k=3)
    print(f"raw hit@3 {raw['hit_rate']:.2f}   condensed hit@3 {rew['hit_rate']:.2f}")
