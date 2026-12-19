"""Step 2: finish these tests BEFORE you write trim(). Run: pytest -q"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from history import to_messages, trim

words = lambda s: len(s.split())   # simple counter so tests are easy to reason about


def test_under_budget_unchanged():
    m = to_messages([("user", "hi there"), ("assistant", "hello")])
    assert trim(m, 1000, words) == m


def test_over_budget_drops_oldest_first():
    # TODO: build 10 turns + a newest user message; trim to 100 words;
    # assert the newest is kept, the first message is gone, and the total is <= 100
    ...


def test_never_empty():
    # TODO: one very long user message with a tiny budget -> still returned
    ...


def test_does_not_start_with_assistant():
    # TODO
    ...
