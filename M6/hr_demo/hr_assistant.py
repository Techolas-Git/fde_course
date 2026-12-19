"""Instructor demo: the HR policy assistant (M6.01–M6.05 version: ingestion + first answers with page citations).

  python3 hr_demo/hr_assistant.py ingest            # parse, OCR, split, embed, store (safe to re-run)
  python3 hr_demo/hr_assistant.py ask "question"     # one question
  python3 hr_demo/hr_assistant.py demo              # the 8 demo questions used in M6.04

Embedder: the course embedder, fitted ONCE on a fixed background corpus and saved to models/, so the same
model embeds documents and questions. Swap in --model bge-m3 or openai for real projects.
"""
import argparse, glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ragkit import parse, pipeline, answer
from ragkit.embed import get_embedder
from ragkit.store import SQLiteStore

HR = "data/hr_policies"
DB = "hr_demo/hr.db"
MODEL = "models/course_embedder.pkl"
DEMO_QS = [
    "How many casual leave days do I get in a year?",
    "Do I need a medical certificate for sick leave?",
    "What is the daily allowance for a trip to Bengaluru?",
    "How many days can I work from home?",
    "How long does the grievance committee take to reply?",
    "What happens if my manager doesn't approve my leave?",
    "Is there a gym membership benefit?",
    "What is the company's stock option policy?",
]


def background_corpus():
    """Fit the course embedder on a fixed corpus: the FAQ sentences + the policy text as it was in M6.01."""
    texts = [l.split("\t")[1].strip() for l in open("data/faq_200.tsv")]
    for pdf in sorted(glob.glob(HR + "/*.pdf")):
        texts += [b["text"] for b in parse.parse_pdf(pdf) if b["text"]]
    return texts


def embedder(name="course"):
    if name == "course" and not os.path.exists(MODEL):
        return get_embedder("course", fit_texts=background_corpus(), path=MODEL)
    return get_embedder(name, path=MODEL)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["ingest", "ask", "demo"])
    ap.add_argument("question", nargs="?")
    ap.add_argument("--model", default="course")
    ap.add_argument("--mode", default="extractive", choices=["extractive", "llm"])
    a = ap.parse_args()
    emb = embedder(a.model)
    store = SQLiteStore(DB)
    if a.cmd == "ingest":
        print(f"embedder: {emb.model_id}")
        stats = pipeline.ingest_folder(HR, store, emb)
        print(stats, "| chunks in store:", store.count_chunks())
    else:
        qs = [a.question] if a.cmd == "ask" else DEMO_QS
        for q in qs:
            r = answer.answer(q, store, emb, mode=a.mode)
            print(f"\nQ: {q}\n   best match {r['best_score']:.2f}{'  -> REFUSED' if r['refused'] else ''}\nA: {r['answer']}")
