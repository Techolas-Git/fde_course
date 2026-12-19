"""M4.07 demo step: the support assistant classifies every message and pulls out the order ID
as VALIDATED JSON (a Triage object), ready for the order-lookup tool in M4.11.

    python3 structured_demos/intent_demo.py                      # replay, hosted sample
    LLM_MODEL=local python3 structured_demos/intent_demo.py      # replay, local-model sample
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from llm import get_client
from structured import ExtractionFailed
from structured.tasks import triage

LABELS = ["order_status", "return", "complaint", "other"]


def load():
    with open(os.path.join(ROOT, "data", "support_intents.jsonl"), encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def confusion(pairs, labels=LABELS):
    """pairs: (true, predicted). Rows = true label, columns = predicted (as in F3.17)."""
    m = {t: {p: 0 for p in labels} for t in labels}
    for t, p in pairs:
        m[t][p] += 1
    w = max(map(len, labels)) + 1
    lines = ["true \\ pred".ljust(w + 2) + "".join(l[:9].rjust(10) for l in labels)]
    for t in labels:
        lines.append(t.ljust(w + 2) + "".join(str(m[t][p]).rjust(10) for p in labels))
    return "\n".join(lines)


def run(llm, rows, verbose=True):
    pairs, ids_right, retries = [], 0, 0
    for row in rows:
        try:
            ex = triage(llm, row["text"], log=(lambda m: print(f"  #{row['id']:<2}{m}")) if verbose else (lambda *_: None))
        except ExtractionFailed as e:
            print(f"  #{row['id']:<2} FAILED: {e.errors}")
            pairs.append((row["intent"], "other"))
            continue
        retries += ex.attempts - 1
        t = ex.value
        pred = t.intent.value
        pairs.append((row["intent"], pred))
        ids_right += t.order_id == row["order_id"]
        if verbose and pred != row["intent"]:
            print(f"  wrong #{row['id']:<2} {row['text'][:40]:40} -> {pred} (true: {row['intent']})")
    acc = sum(t == p for t, p in pairs) / len(pairs)
    print(f"Intent accuracy: {sum(t == p for t, p in pairs)}/{len(pairs)} ({acc:.0%}) · "
          f"order IDs right: {ids_right}/{len(rows)} · retries used: {retries}")
    print(confusion(pairs))
    return acc


if __name__ == "__main__":
    llm = get_client(os.getenv("LLM_PROVIDER", "replay"))
    rows = load()
    ex = triage(llm, rows[0]["text"], log=lambda *_: None)
    print("One message ->", rows[0]["text"])
    print("Validated  ->", ex.value.model_dump_json())
    print()
    run(llm, rows)
