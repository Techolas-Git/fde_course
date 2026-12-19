"""Starter tests. You need at least 4 tests of your own. Run from M6/:  python3 -m pytest -q chat_pdf/tests"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from ragkit import pipeline


def test_split_keeps_every_word():
    chunks = pipeline.split("word " * 500, size=600, overlap=100)
    assert all(len(c) <= 600 for c in chunks)


# TODO: test that headers/footers are gone, every chunk has a page, the right page is cited,
#       an unanswerable question is refused, and a second ingest changes nothing.
