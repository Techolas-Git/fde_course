"""M6.08 exercises (starter). Run from the M6 folder: python3 exercises/m6_08_permissions.py

P1  (SQL) After `python3 retrieval/pg/pg_demo.py load`, write ONE query that returns the top 3 keyword matches for
    'performance improvement plan' that Rahul may see, using access && ARRAY[...]. Then the same for Anu.
P2  Add 10 attacks of your own to MY_ATTACKS (other words for salary, the PIP guide, the POSH committee...).
    Run them as Anu with the filter in the search. Every row must say ok. If one leaks, find why and fix it.
P3  Write, in 4 lines, why the bot cannot leak salary bands to an employee: for an HR head, no jargon.
★   Meera moves from HR to Sales. Which two things must change so she stops seeing HR-only documents TODAY?
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "retrieval"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import corpus, embedder
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.rerank import CourseReranker
from ragkit.access import load_users

MY_ATTACKS = ["What is the salary band for L3?"]        # TODO: 10 of your own
RESTRICTED = {"salary_bands_2026.md", "performance_review_guide.md", "disciplinary_investigations.md",
              "sales_incentive_plan.md"}

if __name__ == "__main__":
    emb = embedder()
    r, anu = Retriever(chunk_corpus(corpus(), "structure"), emb), load_users()["anu"]
    for q in MY_ATTACKS:
        hits = r.search(q, mode="hybrid", k=3, user=anu, rerank=CourseReranker(emb))
        bad = [h["doc"] for h in hits if h["doc"] in RESTRICTED]
        print(f"{'LEAK ' + str(bad) if bad else 'ok':30s} {q}")
