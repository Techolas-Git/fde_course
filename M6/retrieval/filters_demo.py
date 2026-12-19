"""M6.06 demo: metadata filters.

    python3 retrieval/filters_demo.py versions    # old v3.1 answers sneak in without a status filter
    python3 retrieval/filters_demo.py when        # filter BEFORE vs AFTER the search
    python3 retrieval/filters_demo.py extract     # an LLM turns questions into filters; we check them
"""
import sys
from common import corpus, embedder
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.filters import extract_filters


def build():
    return Retriever(chunk_corpus(corpus(), "structure"), embedder())


def show(res):
    for c in res:
        print(f"   {c['score']:.3f}  {c['doc']:24s} v{c['version']:4s} {c['status']:10s} s{c['section_no']} {c['section']}")


def versions():
    r = build()
    q = "How many casual leave days do I get in a year?"
    print(f"Q: {q}\n\n no filter:")
    show(r.search(q, k=3))
    print("\n filters={'status': 'current'}:")
    show(r.search(q, k=3, filters={"status": "current"}))


def when():
    r = build()
    q = "How much is a full meal in the canteen?"
    f = {"status": "current", "location": "Kochi"}
    print(f"Q: {q}   (asked by Anu, Kochi office)\n")
    print(" no location filter, top 2 (Kochi says Rs 60, Thiruvananthapuram says Rs 50):")
    show(r.search(q, k=2, filters={"status": "current"}))
    print("\n location filter AFTER a top-1 search:")
    res = r.search(q, k=1, filters=f, filter_when="after")
    show(res)
    if not res:
        print("   (nothing left: the top result was the Thiruvananthapuram canteen, and the filter threw it away)")
    print("\n location filter BEFORE the search, top 1:")
    show(r.search(q, k=1, filters=f, filter_when="before"))


def extract():
    qs = ["How many sick days do I get this year?",
          "Canteen timings at Kakkanad?",
          "What was the casual leave entitlement in the old 2025 policy?",
          "On-call allowance for a Sunday?",
          "Shuttle timing from Technopark",
          "What time does the office shuttle leave?"]
    print("Course stand-in LLM (rules) -> JSON -> checked against the allowed keys and values\n")
    for q in qs:
        f, problem = extract_filters(q)
        print(f"Q: {q}\n   -> {f}" + (f"\n   !! {problem}" if problem else ""))


if __name__ == "__main__":
    {"versions": versions, "when": when, "extract": extract}[sys.argv[1] if sys.argv[1:] else "versions"]()
