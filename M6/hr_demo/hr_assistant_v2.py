"""Instructor demo: the HR policy assistant, M6.06-M6.10 version.

Structure chunks with metadata -> access filter (who is asking) -> checked metadata filters -> hybrid search
-> rerank -> cited answer, with version conflicts flagged; --agent adds the multi-step loop (M6.10).

  python3 hr_demo/hr_assistant_v2.py ask "How many casual leave days do I get?" --user anu
  python3 hr_demo/hr_assistant_v2.py ask "What is the L3 salary band?" --user rahul
  python3 hr_demo/hr_assistant_v2.py ask "Compare leave rules for probation vs permanent staff" --agent
  python3 hr_demo/hr_assistant_v2.py demo          # the demo questions from the M6.06-M6.10 slides
"""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "retrieval"))
from common import corpus, embedder
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.rerank import CourseReranker
from ragkit.filters import extract_filters
from ragkit.access import load_users
from ragkit.citations import cited_answer, conflicts, format_answer
from ragkit.rewrite import translate, looks_manglish
from ragkit.agent import Agent

DEMO = [("anu", "How many casual leave days do I get in a year?"),
        ("anu", "Will the company pay my speeding challan?"),
        ("anu", "What is the salary band for L3?"),
        ("rahul", "What is the salary band for L3?"),
        ("anu", "Kakkanad canteenil oonu ethrayanu?"),
        ("anu", "Is there a gym membership benefit?")]


def ask(r, emb, rr, user, q, agent=False):
    if agent:
        return Agent(r, emb, rr, user=user).run(q)[0]
    sq = translate(q) if looks_manglish(q) else q
    filters, problem = extract_filters(sq)
    hits = r.search(sq, mode="hybrid", k=3, filters=filters, user=user, rerank=rr)
    res = cited_answer(sq, hits, emb)
    notes = conflicts(hits) + ([problem] if problem else [])
    return format_answer(res, notes)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["ask", "demo"])
    ap.add_argument("question", nargs="?")
    ap.add_argument("--user", default="anu", choices=["anu", "rahul", "meera"])
    ap.add_argument("--agent", action="store_true")
    a = ap.parse_args()
    emb = embedder()
    r = Retriever(chunk_corpus(corpus(), "structure"), emb)
    rr = CourseReranker(emb)
    users = load_users()
    items = [(a.user, a.question)] if a.cmd == "ask" else DEMO
    for uid, q in items:
        print(f"[{users[uid]['name']}] Q: {q}\n{ask(r, emb, rr, users[uid], q, a.agent)}\n")
