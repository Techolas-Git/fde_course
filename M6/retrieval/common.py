"""Shared set-up for the M6.06-M6.08 demos: the HR course corpus, one course embedder, the retrieval set."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ragkit.chunking import load_corpus, sections
from ragkit.embed import get_embedder

MODEL = "models/course_embedder_m6b.pkl"


def corpus():
    return load_corpus("data/hr_corpus")


def embedder():
    """The course MEANING embedder (ragkit/embed.py), fitted ONCE on every section of the corpus + the FAQ sentences,
    then saved. Every strategy is embedded with this same model, so comparisons are fair.
    For real projects use bge-m3 or a hosted model (get_embedder("bge-m3") / ("openai"))."""
    if os.path.exists(MODEL):
        return get_embedder("course-meaning", path=MODEL)
    texts = [l.split("\t")[1].strip() for l in open("data/faq_200.tsv")]
    for d in corpus():
        texts += [f"{s['section']}: {s['text']}" for s in sections(d)]
    return get_embedder("course-meaning", fit_texts=texts, path=MODEL)


def questions(path="data/hr_eval/retrieval_20.json"):
    return json.load(open(path))
