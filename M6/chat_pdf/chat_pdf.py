"""Chat with a PDF (M6 graded mini-project, M6.03–M6.05) - STARTER. Due: at the start of M6.06, as a pull request.

  python3 chat_pdf/chat_pdf.py ingest path/to/your.pdf
  python3 chat_pdf/chat_pdf.py ask "your question"
  python3 chat_pdf/chat_pdf.py eval chat_pdf/eval_questions.json

You may reuse the course library (ragkit/) from class, or write your own parts. Either way you must be able to
explain every line you submit (the "Explain your RAG" check is 4 of the 20 marks). Log AI help in AI_USE_LOG.md.
"""
import argparse, json, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from ragkit import pipeline, answer, parse
from ragkit.embed import get_embedder, CourseEmbedder
from ragkit.store import SQLiteStore

DB = os.path.join(HERE, "chat.db")
MODEL = os.path.join(HERE, "embedder.pkl")
NOT_FOUND = "I couldn't find that in this document."


def get_emb(pdf=None, name=os.environ.get("EMBEDDER", "course")):
    """Done for you: fit the course embedder ONCE, save it, and reuse it for documents AND questions."""
    if name != "course":
        return get_embedder(name)
    if os.path.exists(MODEL):
        return CourseEmbedder.load(MODEL)
    texts = [l.split("\t")[1].strip() for l in open(os.path.join(HERE, "..", "data", "faq_200.tsv"))]
    if pdf:
        texts += [b["text"] for b in parse.parse_pdf(pdf) if b["text"]]
    return get_embedder("course", fit_texts=texts, path=MODEL)


def get_store(path=DB, dim=128):
    """Done for you: SQLite while you build; your submission must use pgvector (set DATABASE_URL) or Qdrant."""
    if os.environ.get("DATABASE_URL"):
        from ragkit.store import PgVectorStore
        return PgVectorStore(os.environ["DATABASE_URL"], dim)
    return SQLiteStore(path)


def ingest(pdf, store, emb, log=print):
    """TODO 1: ingest one PDF so that
       - every chunk keeps doc, page and section (citations depend on it)
       - scanned pages go through OCR (hint: pipeline.load_blocks does this; check it worked!)
       - running it twice does not duplicate anything (hint: pipeline.ingest_folder works on a folder)
    Return the stats dict."""
    raise NotImplementedError


def ask(q, store, emb, threshold=0.25):
    """TODO 2: retrieve the top chunks, then either
       - answer with page citations like [HR_Leave_Policy.pdf p.2], or
       - return NOT_FOUND when the answer isn't in the PDF.
    Decide your threshold from your eval results, not by guessing. Return a dict with at least
    answer, citations, best_score, refused."""
    raise NotImplementedError


def run_eval(path, store, emb):
    """TODO 3: for each {"q", "page"} item (page = null when the PDF does NOT answer it):
       PASS = cited the expected page, or refused when page is null. Return (passed, rows)."""
    raise NotImplementedError


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["ingest", "ask", "eval"])
    ap.add_argument("arg")
    a = ap.parse_args()
    store = get_store()
    emb = get_emb(a.arg if a.cmd == "ingest" else None)
    if a.cmd == "ingest":
        print(ingest(a.arg, store, emb))
    elif a.cmd == "ask":
        print(ask(a.arg, store, emb)["answer"])
    else:
        ok, rows = run_eval(a.arg, store, emb)
        for r in rows:
            print(r)
        print(f"{ok}/{len(rows)} passed")
