"""Shared set-up for the city travel guide (M6.11-M6.15): the Kochi course corpus and its own course embedder.

Your guide uses YOUR city's approved sources: put them in data/travel_<city>/ with a manifest like
data/travel_kochi/manifest.json (category, area, season, source, source_url, licence, last_updated).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from ragkit.chunking import load_corpus, sections
from ragkit.embed import get_embedder

CORPUS = os.path.join(ROOT, "data/travel_kochi")
MODEL = os.path.join(ROOT, "models/course_embedder_travel.pkl")


def corpus(folder=CORPUS):
    return load_corpus(folder)


def embedder(folder=CORPUS, path=MODEL):
    """The course meaning embedder, fitted once on every section of the travel corpus (same idea as M6.06)."""
    if os.path.exists(path):
        return get_embedder("course-meaning", path=path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    texts = [f"{s['section']}: {s['text']}" for d in corpus(folder) for s in sections(d)]
    return get_embedder("course-meaning", fit_texts=texts, path=path)


def load(name):
    return json.load(open(os.path.join(ROOT, "data/travel_eval", name)))
