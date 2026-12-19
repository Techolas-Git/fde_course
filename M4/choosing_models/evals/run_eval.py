"""Run the 20-question support eval set on one or more models and score them.

    python3 choosing_models/evals/run_eval.py --providers fake
    python3 choosing_models/evals/run_eval.py --providers claude,openai,gemini

A question PASSES when the reply contains at least one phrase from "any" (and one
from "also" if given), none from "not", and is in Malayalam script when "lang" is "ml".
Simple keyword checks are a start, not the end: read the failures yourself.
"""
import argparse
import csv
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from llm import Message, get_client, with_retries
from llm.pricing import cost_inr, rupees
from support_assistant.policy import STORE_POLICY


def load(path=os.path.join(HERE, "support_eval.jsonl")):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def check(item, reply):
    low = reply.lower()
    ok = any(p.lower() in low for p in item["any"])
    if item.get("also"):
        ok = ok and any(p.lower() in low for p in item["also"])
    if any(p.lower() in low for p in item.get("not", [])):
        ok = False
    if item.get("lang") == "ml" and not re.search(r"[ഀ-ൿ]", reply):
        ok = False
    return ok


def run(provider, items, out_rows):
    llm = get_client(provider, **({"first_token_delay": 0.02, "per_token_delay": 0} if provider == "fake" else {}))
    passed, rupee, secs = 0, 0.0, []
    for it in items:
        r = with_retries(lambda: llm.chat([Message("user", it["q"])], system=STORE_POLICY, temperature=0),
                         log=lambda *_: None)
        ok = check(it, r.text)
        passed += ok
        rupee += cost_inr(r.model, r.input_tokens, r.output_tokens)
        secs.append(r.seconds)
        out_rows.append([provider, r.model, it["id"], "PASS" if ok else "FAIL", r.text.replace("\n", " ")])
        if not ok:
            print(f"  FAIL #{it['id']:>2} {it['q'][:44]:44} -> {r.text[:60]}")
    print(f"{provider}/{llm.model}: {passed}/{len(items)} passed, cost {rupees(rupee)} for the set, "
          f"median {statistics.median(secs):.2f} s per answer\n")
    return passed


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--providers", default="fake")
    a = ap.parse_args()
    items, rows = load(), []
    for p in a.providers.split(","):
        run(p.strip(), items, rows)
    with open(os.path.join(HERE, "results.csv"), "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["provider", "model", "id", "result", "reply"]] + rows)
    print("details saved to choosing_models/evals/results.csv")
