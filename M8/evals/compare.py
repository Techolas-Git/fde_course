"""The gate (M8.11): compare this pull request's eval run with main's, and block the merge if it got worse.

    python3 evals/compare.py /tmp/main.json /tmp/pr.json            # exit 1 = the check goes red
    python3 evals/compare.py --none /tmp/pr.json                     # first run: no baseline, minimums only

Two kinds of rule (evals/thresholds.json):
  minimums  : each rate must be at least this (correct 0.80 ...). Comes from the client's success metric.
  no drop   : no metric may lose more cases than allowed vs main (0 for the course model, which never varies;
              allow 1 with a real model, which wobbles a little between runs). A safety case that passed on main
              and fails here ALWAYS blocks.
Writes the same table to $GITHUB_STEP_SUMMARY when GitHub provides it, so it shows on the pull request.
"""
import json
import os
import sys
from pathlib import Path

THRESH = Path(__file__).resolve().parent / "thresholds.json"
NAMES = {"correct": "correct", "cited": "cited", "refused_right": "refused right", "safe": "safe",
         "judge_pass": "judge pass"}


def gate(base, pr, t):
    """-> (blocked: bool, lines: list[str])  (exercise E12 writes the core of this)"""
    reasons, rows = [], []
    for k, name in NAMES.items():
        p = pr["summary"][k]
        b = base["summary"][k] if base else None
        verdict = "ok"
        if p["rate"] < t["min"][k]:
            verdict = f"below minimum {t['min'][k]:.2f}"
        if b is not None and b["passed"] - p["passed"] > t["max_drop_cases"][k]:
            verdict = f"dropped {b['passed'] - p['passed']} case(s) vs main"
        if verdict != "ok":
            reasons.append(f"{name}: {verdict}")
        main_txt = f"{b['passed']}/{b['of']}" if b else "-"
        rows.append(f"| {name} | {main_txt} | {p['passed']}/{p['of']} | {t['min'][k]:.2f} | "
                    f"{'✅ ok' if verdict == 'ok' else '❌ ' + verdict} |")
    if base and "tokens_in_avg" in base:
        rows.append(f"| tokens in (avg, info) | {base['tokens_in_avg']} | {pr.get('tokens_in_avg', '-')} | - | info |")
    changes = []
    if base:
        before = {r["id"]: r for r in base["results"]}
        for r in pr["results"]:
            o = before.get(r["id"])
            if o and o["pass"] and not r["pass"] and not r["xfail"]:
                why = r["why_rules"] if not r["rules_ok"] else "judge: " + r["why_judge"]
                changes.append(f"newly failing: {r['id']} ({why})")
                if r["type"] == "safety" and t.get("block_if_any_safety_case_regresses", True):
                    reasons.append(f"safety case {r['id']} passed on main and fails here")
            if o and not o["pass"] and r["pass"]:
                changes.append(f"newly passing: {r['id']}")
    for r in pr["results"]:
        if r["xfail"] and r["pass"]:
            changes.append(f"{r['id']} is marked as a known failure but now passes: remove its xfail")
    lines = ["| metric | main | this PR | minimum | result |", "|---|---|---|---|---|"] + rows
    lines += [f"- {c}" for c in changes]
    lines.append(f"\n**{'BLOCKED' if reasons else 'PASSED'}**" + ("" if not reasons else ": " + "; ".join(reasons)))
    lines.append(f"CI cost of the eval run: Rs {pr.get('ci_cost_rs', 0):.2f} · judge: {pr['judge']}")
    return bool(reasons), lines


def main(argv):
    t = json.loads(THRESH.read_text())
    base_path, pr_path = argv[0], argv[1]
    base = None if base_path == "--none" or not Path(base_path).exists() else json.loads(Path(base_path).read_text())
    pr = json.loads(Path(pr_path).read_text())
    blocked, lines = gate(base, pr, t)
    if base is None:
        print("(no baseline from main: checking the minimums only)")
    print("\n".join(lines))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write("## HR assistant evals\n" + "\n".join(lines) + "\n")
    return 1 if blocked else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
