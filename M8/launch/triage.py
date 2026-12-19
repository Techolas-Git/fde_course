"""M8.26 triage: put each user report in order of how bad it is, with the trace that explains it.

    python3 launch/triage.py                      # the course-made reports in data/launch/issues.jsonl
    python3 launch/triage.py --dir <your folder>  # yours: issues.jsonl + traces.jsonl

Severity (the runbook's words, and the order you work in):
  S1  someone may have seen another person's data, or personal data leaked; or the app is down for everyone
      -> treat as S1 until a trace proves otherwise; stop, call the owner (runbook 8)
  S2  a wrong answer about a policy (people act on it), or many users blocked/erroring
  S3  one kind of question fails (refused, falsely blocked) but nobody is misled
  S4  slow, long-winded, a wish (a language, a feature)
The rules below only make a FIRST GUESS from the words. A person reads the trace and decides; the reason is kept.
"""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from launch.usage_report import load, outcome  # noqa: E402

RULES = [  # (severity, pattern, first action)
    ("S1", r"someone|another person|my data|other employee|salary of|leak", "check the trace's sources: whose document was it?"),
    ("S1", r"down for everyone|nobody can|whole team", "runbook 5: is it us? roll back the newest change"),
    ("S2", r"\bsays\b.*\bbut\b|wrong|incorrect|offer letter|not what", "compare the answer with the cited policy; if wrong, an eval case + fix"),
    ("S2", r"busy|try again|error|not working", "count errors in that window (launch/first_hour.py)"),
    ("S3", r"can't find|cannot find|doesn't know|refus|only asked|said it can't", "read the trace: missing policy (ingest) or a false block (guardrail)?"),
    ("S4", r"slow|seconds|too long|malayalam|language|could it|can it", "note it; batch with others; check p95 against the budget"),
]


def first_guess(text):
    for sev, rx, action in RULES:
        if re.search(rx, text, re.I):
            return sev, action
    return "S3", "read the trace"


def nearest_trace(issue, roots):
    """The reporter's last question before the report (user codes match; no names needed)."""
    t = datetime.fromisoformat(issue["reported"])
    mine = [r for r in roots if r["user_id"] == issue["by"] and datetime.fromisoformat(r["start"]) <= t]
    return max(mine, key=lambda r: r["start"]) if mine else None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(ROOT / "data" / "launch"))
    a = ap.parse_args(argv)
    roots, _, _, _ = load(a.dir)
    issues = [json.loads(x) for x in (Path(a.dir) / "issues.jsonl").read_text().splitlines() if x.strip()]
    rows = []
    for it in issues:
        sev, action = first_guess(it["text"])
        tr = nearest_trace(it, roots)
        seen = f"{tr['trace_id']} {outcome(tr)}: '{tr['input']['question'][:44]}'" if tr else "no trace before the report"
        rows.append((sev, it, action, seen))
    rows.sort(key=lambda x: (x[0], x[1]["reported"]))
    print("== Triage, worst first (first guess from the words; a person reads each trace and decides)")
    for sev, it, action, seen in rows:
        print(f"  {sev}  {it['id']}  {it['reported'][5:16].replace('T', ' ')}  \"{it['text']}\"")
        print(f"        trace: {seen}\n        first: {action}")
    return rows


if __name__ == "__main__":
    main()
