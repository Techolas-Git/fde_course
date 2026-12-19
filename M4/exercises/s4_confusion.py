"""S4 starter: print a confusion matrix for the intent classifier (as in F3.17), WITHOUT pandas.

    python3 exercises/s4_confusion.py            # uses the recorded hosted sample
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from structured_demos.intent_demo import load
from llm import get_client
from structured.tasks import triage

LABELS = ["order_status", "return", "complaint", "other"]


def confusion(pairs, labels=LABELS):
    """pairs: list of (true, predicted). Return a dict of dicts: m[true][pred] = count."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    llm = get_client(os.getenv("LLM_PROVIDER", "replay"), model=os.getenv("LLM_MODEL") or None)
    pairs = [(r["intent"], triage(llm, r["text"], log=lambda *_: None).value.intent.value) for r in load()]
    m = confusion(pairs)
    print("true \\ pred".ljust(14) + "".join(l[:9].rjust(10) for l in LABELS))
    for t in LABELS:
        print(t.ljust(14) + "".join(str(m[t][p]).rjust(10) for p in LABELS))
    # TODO: print accuracy, and the label the model confuses most
