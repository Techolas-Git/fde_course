"""Shared set-up for the M6.09-M6.10 demos (same corpus, embedder and retriever as M6.06-M6.08)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "retrieval"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import corpus, embedder, questions          # noqa: F401  (re-exported)
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.rerank import CourseReranker

CUR = {"status": "current"}


def build():
    emb = embedder()
    return Retriever(chunk_corpus(corpus(), "structure"), emb), emb, CourseReranker(emb)
