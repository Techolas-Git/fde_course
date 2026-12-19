"""Run the 10-question eval set and score the agent. Paste the table into your README.

    python3 data_agent/run_eval.py --provider claude

A NUMBER question passes if a number in the answer is within the tolerance of the
known answer (commas ignored). A TEXT question passes if the known text is in it.
"""
import argparse
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from data_agent.agent import ask, get_model

QUESTIONS = os.getenv("EVAL_FILE", os.path.join(HERE, "eval", "questions.jsonl"))


def numbers(text):
    return [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", text)]


def check(item, answer):
    if item["type"] == "text":
        return item["answer"].lower() in answer.lower()
    tol = item.get("tolerance", 0.5)
    return any(abs(n - item["answer"]) <= tol for n in numbers(answer))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="claude")
    a = ap.parse_args()
    model = get_model(a.provider)
    items = [json.loads(l) for l in open(QUESTIONS, encoding="utf-8") if l.strip()]
    rows, passed = [], 0
    for it in items:
        answer, sqls, r = ask(it["q"], model)
        ok = check(it, answer)
        passed += ok
        rows.append([it["id"], "PASS" if ok else "FAIL", r.steps, it["q"], answer, " | ".join(sqls)])
        print(f"{'PASS' if ok else 'FAIL'}  Q{it['id']:<2} steps {r.steps}  {answer[:70]}")
    print(f"\n{passed}/{len(items)} correct  (target: 8 or more)")
    with open(os.path.join(HERE, "eval", "eval_results.csv"), "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["id", "result", "steps", "question", "answer", "sql"]] + rows)


if __name__ == "__main__":
    main()
