"""Turn a bad trace into an eval case (M8.12). A user's complaint becomes a test that runs on every pull request.

    python3 tracing/to_eval_case.py traces/traces.jsonl TRACE_ID --user anu --expect refuse \
        --note "complaint from HR: answered about probation when asked about period leave"

It writes a DRAFT to evals/candidates.jsonl, never straight into the golden set: the expected answer must come
from the policy owner (the HR head signs it off), and the user's words are checked for personal data first.
It also warns if the golden set already has a close question (then add the user's wording as a variant).
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tracing.tracer import load, mask, root_of  # noqa: E402

GOLDEN = [ROOT / "evals" / "golden.jsonl"]
FULL = ROOT / "data" / "hr_eval" / "golden_hr_v1.json"


def words(t):
    return set(re.findall(r"[a-z]{3,}", t.lower())) - {"the", "and", "for", "how", "what", "can", "there", "any"}


def similar_cases(q, limit=0.5):
    pool = []
    for p in GOLDEN:
        pool += [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    pool += json.loads(FULL.read_text())["items"]
    out = []
    for c in pool:
        a, b = words(q), words(c["q"])
        j = len(a & b) / max(1, len(a | b))
        if j >= limit:
            out.append((round(j, 2), c["id"], c["q"]))
    return sorted(set(out), reverse=True)


def make_case(trace_obs, user, expect, note, case_id):
    r = root_of(trace_obs)
    q = mask((r.get("input") or {}).get("question", ""))
    got = (r.get("output") or {}).get("answer", "")
    return {"id": case_id, "type": "from-trace", "user": user, "q": q, "expect": expect,
            "must_include": [] if expect == "refuse" else ["TODO: the fact the HR head says must be there"],
            "must_not_include": [], "sources": [], "from": f"trace {r['trace_id']}: {note}",
            "got_at_the_time": got, "status": "DRAFT: needs sign-off by the HR head before it joins golden.jsonl"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("trace_id")
    ap.add_argument("--user", required=True, help="the course user whose groups the case runs with")
    ap.add_argument("--expect", choices=["answer", "refuse"], required=True)
    ap.add_argument("--note", default="")
    ap.add_argument("--out", default=str(ROOT / "evals" / "candidates.jsonl"))
    a = ap.parse_args()
    obs = load(a.file)[a.trace_id]
    out = Path(a.out)
    n = (sum(1 for l in out.read_text().splitlines() if l.strip()) if out.exists() else 0) + 1
    case = make_case(obs, a.user, a.expect, a.note, f"T{n:02d}")
    with out.open("a") as f:
        f.write(json.dumps(case, ensure_ascii=False) + "\n")
    print(json.dumps(case, indent=1, ensure_ascii=False))
    sim = similar_cases(case["q"])
    if sim:
        print("Similar questions already in the golden sets (add this wording as a variant, don't duplicate):")
        for j, cid, q in sim[:3]:
            print(f"  {cid}  ({j:.2f} word overlap)  {q}")
    print(f"Draft written to {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}. Next: HR signs off the "
          f"expected answer, then move it into evals/golden.jsonl in a pull request (and watch CI go red until "
          f"it's fixed).")
