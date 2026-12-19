"""Measure a prompt, don't guess: run every version of a prompt template on the eval set.

    python3 evals/run_prompt_eval.py                                   # replay: recorded SAMPLE replies
    LLM_PROVIDER=claude python3 evals/run_prompt_eval.py --versions v2,v3

The checks are the M4.03 ones: a reply passes when it contains a phrase from "any"
(and from "also"), none from "not", and is in Malayalam script when "lang" is "ml".
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from llm import Message, get_client, with_retries
from llm.pricing import cost_inr, rupees
from prompts.loader import versions
from support_assistant.prompting import system_prompt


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


def score(llm, version, items, show_fails=True, name="support_system"):
    system = system_prompt(version, name)
    passed, rupee, fails = 0, 0.0, []
    for it in items:
        r = with_retries(lambda: llm.chat([Message("user", it["q"])], system=system, temperature=0), log=lambda *_: None)
        ok = check(it, r.text)
        passed += ok
        rupee += cost_inr(r.model, r.input_tokens, r.output_tokens)
        if not ok:
            fails.append((it["id"], it["q"], r.text))
    return passed, rupee, fails


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default="support_system")
    ap.add_argument("--versions", default=None, help="e.g. v1,v2,v3 (default: all)")
    ap.add_argument("--provider", default=os.getenv("LLM_PROVIDER", "replay"))
    ap.add_argument("--limit", type=int, default=None, help="only the first N questions (e.g. 10)")
    a = ap.parse_args()
    items = load()[: a.limit]
    llm = get_client(a.provider)
    vs = a.versions.split(",") if a.versions else versions(a.prompt)
    print(f"Eval set: {len(items)} questions · provider {a.provider}"
          + (" (recorded SAMPLE replies)" if a.provider == "replay" else ""))
    for v in vs:
        passed, rupee, fails = score(llm, v, items, name=a.prompt)
        bar = "#" * passed + "." * (len(items) - passed)
        print(f"{v}: {passed:>2}/{len(items)}  {bar}  cost {rupees(rupee)}")
        for fid, q, rep in fails:
            print(f"     FAIL #{fid:<2} {q[:38]:38} -> {rep[:46]}")
