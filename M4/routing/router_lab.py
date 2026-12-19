"""Exercises R1 and R2 + the M4.13 demo: does routing actually help? MEASURE it.

    python3 routing/router_lab.py                 # stand-in models (method only, numbers not real quality)
    python3 routing/router_lab.py --real          # Ollama (local) + Claude (hosted): real numbers

Compares on 30 labelled support messages (English + Manglish):
  A. always the big hosted model
  B. cascade: small local model first, escalate when it is less than 75% sure
  C. by sensitivity: personal data never leaves for the hosted API
and then (R2) shows the fallback when the hosted model times out.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from llm.errors import TimedOut
from llm.fake import rough_tokens
from llm.pricing import cost_inr, rupees
from llm.router import Routed, by_sensitivity, cascade, has_personal_data, with_fallback

LABELS = ["order_status", "return", "complaint", "other"]
SYSTEM_TOKENS = 280          # the classifier prompt: labels, rules, 4 examples
BIG = "claude-sonnet-5-5"

KEYWORDS = {   # what a small model "knows": common English cues only, no Manglish
    "order_status": ["where is", "shipped", "arrive", "status", "delivery date", "packed", "delivered"],
    "return": ["return", "send back", "refund", "wrong item"],
    "complaint": ["rude", "worst", "bad service", "charged twice"],
}


class SmallLocal:
    """Stand-in for a small local model (e.g. a 3B model in Ollama): keyword rules with a confidence.
    It is genuinely weak on Manglish and on messages with two signals, like a small model."""
    name = "local-small (stand-in)"

    def classify(self, text):
        low = text.lower()
        hits = {lab: sum(k in low for k in kws) for lab, kws in KEYWORDS.items()}
        best = max(hits, key=hits.get)
        n, total = hits[best], sum(hits.values())
        if n == 0:
            return "other", 0.55, SYSTEM_TOKENS + rough_tokens(text), 3
        conf = 0.9 if n == total else 0.6         # two kinds of signal -> not sure
        return best, conf, SYSTEM_TOKENS + rough_tokens(text), 3


class BigHosted:
    """Stand-in for a big hosted model: correct except on the messages marked "hard" in the set.
    (A stand-in that reads the answer key: it shows the METHOD, not real model quality.)"""
    name = "hosted-big (stand-in)"

    def __init__(self, items, fail=False):
        self.truth = {it["text"]: it for it in items}
        self.fail = fail

    def classify(self, text):
        if self.fail:
            raise TimedOut("no answer in 10 s")
        it = self.truth[text]
        label = it["label"] if not it.get("hard") else ("complaint" if it["label"] != "complaint" else "return")
        return label, 0.95, SYSTEM_TOKENS + rough_tokens(text), 3


def one(model, text):
    label, conf, tin, tout = model.classify(text)
    return Routed(label, model.name, conf, tin, tout)


def score(name, results, items, note=""):
    right = sum(r.label == it["label"] for r, it in zip(results, items))
    big_calls = sum("hosted" in r.model or "escalated" in r.note for r in results)
    inr = sum(cost_inr(BIG, r.input_tokens, r.output_tokens) for r in results if "hosted" in r.model or "escalated" in r.note)
    per10k = inr / len(items) * 10_000
    shown = "₹0" if per10k == 0 else rupees(per10k)
    print(f"{name:<24}{right:>3}/{len(items)} right   hosted calls {big_calls:>2}/{len(items)}   "
          f"₹ per 10,000 messages {shown:>8}  {note}")
    return right, per10k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--real", action="store_true")
    a = ap.parse_args()
    items = [json.loads(l) for l in open(os.path.join(HERE, "messages.jsonl"), encoding="utf-8")]
    if a.real:
        from routing.classifiers import HostedClassifier, LocalClassifier
        small, big = LocalClassifier(), HostedClassifier()
    else:
        small, big = SmallLocal(), BigHosted(items)

    print(f"30 support messages, big model priced as {BIG}\n")
    always = [one(big, it["text"]) for it in items]
    score("A. always big", always, items)
    small_only = [one(small, it["text"]) for it in items]
    score("   (small only)", small_only, items, "for reference, ₹0 but weaker")
    cas = [cascade(it["text"], small, big) for it in items]
    score("B. cascade (0.75)", cas, items)
    sens = [by_sensitivity(it["text"], small, big) for it in items]
    score("C. by sensitivity", sens, items, f"{sum(has_personal_data(i['text']) for i in items)} messages kept local")

    print("\nwhere the cascade escalated:")
    for r, it in zip(cas, items):
        if r.note:
            print(f"  #{it['id']:<2} {it['text'][:46]:<46} -> {r.label:<12} {'ok' if r.label == it['label'] else 'WRONG'}")

    print("\nR2: fallback when the hosted model times out")
    down = BigHosted(items, fail=True) if not a.real else HostedClassifier(timeout=0.001)
    r = with_fallback("Where is my order NK-10234?", down, small, log=print)
    print(f"  answered by {r.model}: {r.label} ({r.note})")


if __name__ == "__main__":
    main()
