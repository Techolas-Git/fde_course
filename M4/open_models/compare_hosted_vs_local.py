"""M4.08 demo step: the support assistant's classifier on a hosted model vs an open model on your laptop.

A FAIR comparison: the same 20 messages, the same prompt template, the same Pydantic check.

    python3 open_models/compare_hosted_vs_local.py                          # recorded SAMPLE replies
    python3 open_models/compare_hosted_vs_local.py --hosted claude --local ollama:qwen3:4b
"""
import argparse
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from llm import get_client
from llm.pricing import cost_inr, rupees
from structured import ExtractionFailed
from structured.tasks import triage
from structured_demos.intent_demo import load

ML = re.compile(r"[ഀ-ൿ]")


def measure(llm, rows):
    right = ml_right = ml_total = retries = fails = 0
    rupee, secs = 0.0, []
    for row in rows:
        is_ml = bool(ML.search(row["text"])) or row["id"] in (7, 8, 18)   # Malayalam script or Manglish
        ml_total += is_ml
        try:
            ex = triage(llm, row["text"], log=lambda *_: None)
        except ExtractionFailed:
            fails += 1
            continue
        retries += ex.attempts - 1
        ok = ex.value.intent.value == row["intent"]
        right += ok
        ml_right += ok and is_ml
        rupee += sum(cost_inr(r.model, r.input_tokens, r.output_tokens) for r in ex.replies)
        secs.append(sum(r.seconds for r in ex.replies))
    return dict(model=ex.replies[0].model, right=right, n=len(rows), ml=f"{ml_right}/{ml_total}", retries=retries,
                fails=fails, median_s=statistics.median(secs), rupee_set=rupee, rupee_1k=rupee / len(rows) * 1000)


def client(spec):
    prov, _, model = spec.partition(":")
    return get_client(prov, model=model or None)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hosted", default="replay:hosted")
    ap.add_argument("--local", default="replay:local")
    a = ap.parse_args()
    rows = load()
    if "replay" in a.hosted + a.local:
        print("[recorded SAMPLE replies: run with real providers for your own numbers]")
    print(f"{'':12}{'model':18}{'intent':>8}{'ML/Manglish':>13}{'retries':>9}{'median s':>10}{'₹ / 1,000 msgs':>16}")
    for label, spec in (("hosted", a.hosted), ("local", a.local)):
        m = measure(client(spec), rows)
        print(f"{label:12}{m['model']:18}{m['right']:>5}/{m['n']}{m['ml']:>13}{m['retries']:>9}{m['median_s']:>10.2f}"
              f"{(rupees(m["rupee_1k"]) if m["rupee_1k"] else "₹0"):>16}")
    print("\nLocal = ₹0 per call, but: a laptop or server to run it, slower answers, and you maintain it.")
