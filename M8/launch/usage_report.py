"""M8.20 usage numbers for the adoption report, straight from the launch traces.

    python3 launch/usage_report.py                       # the course-made launch week in data/launch/
    python3 launch/usage_report.py --dir <your folder>   # yours: traces.jsonl, invited.json, change_log.jsonl
    python3 launch/usage_report.py --markdown            # section 2 of ADOPTION_REPORT.md, ready to paste

Every number says where it comes from. Nothing here identifies a person: user codes are hashes (M8.12).
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tracing.dashboard import pct  # noqa: E402

ACTIVE_MIN = 3          # 'active' = asked 3 or more questions in the week


def load(folder):
    folder = Path(folder)
    rows = [json.loads(x) for x in (folder / "traces.jsonl").read_text().splitlines() if x.strip()]
    roots = [r for r in rows if r.get("type") != "score" and r.get("parent_id") is None]
    scores = [r for r in rows if r.get("type") == "score"]
    invited = json.loads((folder / "invited.json").read_text())
    changes = [json.loads(x) for x in (folder / "change_log.jsonl").read_text().splitlines() if x.strip()] \
        if (folder / "change_log.jsonl").exists() else []
    return roots, scores, invited, changes


def outcome(r):
    """answered (with a citation) | refused (honest 'not in the policies') | blocked (a guardrail) | error"""
    if r["level"] == "ERROR":
        return "error"
    if (r.get("metadata") or {}).get("guardrail"):
        return "blocked"
    return "refused" if (r.get("output") or {}).get("refused") else "answered"


def summary(roots, scores, invited):
    per_user = Counter(r["user_id"] for r in roots)
    out = Counter(outcome(r) for r in roots)
    ok = [r for r in roots if outcome(r) != "error"]
    thumbs = Counter(s["value"] for s in scores)
    days = sorted({r["start"][:10] for r in roots})
    return {
        "invited": len(invited), "consented": sum(1 for u in invited if u.get("consent")),
        "tried": len(per_user), "active": sum(1 for v in per_user.values() if v >= ACTIVE_MIN),
        "questions": len(roots), "days": len(days),
        "per_active_user_per_day": round(sum(v for v in per_user.values() if v >= ACTIVE_MIN)
                                         / max(1, sum(1 for v in per_user.values() if v >= ACTIVE_MIN)) / max(1, len(days)), 1),
        "outcomes": {k: out.get(k, 0) for k in ("answered", "refused", "blocked", "error")},
        "thumbs_up": thumbs.get(1, 0), "thumbs_down": thumbs.get(0, 0),
        "p95_ms": round(pct([r["ms"] for r in ok], 95)), "p50_ms": round(pct([r["ms"] for r in ok], 50)),
        "rs_total": round(sum(r["cost"].get("total_rs", 0) for r in roots), 2),
        "rs_per_question": round(sum(r["cost"].get("total_rs", 0) for r in roots) / max(1, len(roots)), 4),
    }


def per_day(roots):
    d = defaultdict(list)
    for r in roots:
        d[r["start"][:10]].append(r)
    out = []
    for day in sorted(d):
        rs = d[day]
        c = Counter(outcome(r) for r in rs)
        out.append((day, len(rs), len({r["user_id"] for r in rs}), c["answered"], c["refused"], c["blocked"], c["error"]))
    return out


def change_effects(roots, scores, changes):
    """Before vs after each change, on the measure the change was meant to move."""
    def when(r):
        return datetime.fromisoformat(r["start"])
    thumbs = {s["trace_id"]: s["value"] for s in scores}
    lines = []
    for ch in changes:
        t = datetime.fromisoformat(ch["when"])
        before = [r for r in roots if when(r) < t]
        after = [r for r in roots if when(r) >= t]
        w = ch["what"].lower()
        if "encash" in w:
            pick = lambda rs: [r for r in rs if "encash" in r["input"]["question"].lower()]  # noqa: E731
            m = lambda rs: f"{sum(outcome(r) == 'answered' for r in pick(rs))}/{len(pick(rs))} encashment questions answered"  # noqa: E731
        elif "cancel" in w:
            pick = lambda rs: [r for r in rs if "cancel" in r["input"]["question"].lower()]  # noqa: E731
            m = lambda rs: f"{sum(outcome(r) == 'blocked' for r in pick(rs))}/{len(pick(rs))} 'cancel' questions blocked"  # noqa: E731
        else:
            def m(rs):
                rated = [thumbs[r["trace_id"]] for r in rs if r["trace_id"] in thumbs]
                return f"thumbs up {sum(rated)}/{len(rated)} of rated answers"
        lines.append((ch["id"], ch["when"][:16].replace("T", " "), ch["what"], m(before), m(after)))
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(ROOT / "data" / "launch"))
    ap.add_argument("--markdown", action="store_true")
    a = ap.parse_args(argv)
    roots, scores, invited, changes = load(a.dir)
    s = summary(roots, scores, invited)
    o = s["outcomes"]
    rows = [("Invited / consented / tried / active (3+ questions)", f"{s['invited']} / {s['consented']} / {s['tried']} / {s['active']}"),
            ("Questions asked", f"{s['questions']} over {s['days']} days"),
            ("Questions per active user per day", s["per_active_user_per_day"]),
            ("Answered with a citation / refused / blocked / error",
             " / ".join(f"{o[k]} ({o[k] / s['questions']:.0%})" for k in ("answered", "refused", "blocked", "error"))),
            ("Thumbs up / down (of those rated)", f"{s['thumbs_up']} / {s['thumbs_down']}"),
            ("p50 / p95 time to answer", f"{s['p50_ms'] / 1000:.1f} s / {s['p95_ms'] / 1000:.1f} s"),
            ("Cost a question / in total", f"Rs {s['rs_per_question']} / Rs {s['rs_total']}")]
    if a.markdown:
        print("| Measure | Value |\n|---|---|")
        for k, v in rows:
            print(f"| {k} | {v} |")
        print("\n| Change | When | Before | After |\n|---|---|---|---|")
        for cid, when, what, b, af in change_effects(roots, scores, changes):
            print(f"| {cid} {what} | {when} | {b} | {af} |")
        return s
    print(f"== The launch week (from {Path(a.dir).name}/traces.jsonl; course-made)")
    for k, v in rows:
        print(f"  {k:<54} {v}")
    print("\n== Per day")
    print(f"  {'day':<11}{'questions':>10}{'users':>7}{'answered':>10}{'refused':>9}{'blocked':>9}{'errors':>8}")
    for day, nq, nu, a1, r1, b1, e1 in per_day(roots):
        print(f"  {day:<11}{nq:>10}{nu:>7}{a1:>10}{r1:>9}{b1:>9}{e1:>8}")
    print("\n== Did each change do what it was for? (before -> after)")
    for cid, when, what, b, af in change_effects(roots, scores, changes):
        print(f"  {cid} {when}  {what}\n       before: {b}   after: {af}")
    print("\n== Who stopped, or never really started? (user codes only; ask them why in M8.20)")
    per_user = Counter(r["user_id"] for r in roots)
    last = {}
    for r in roots:
        last[r["user_id"]] = max(last.get(r["user_id"], ""), r["start"][:10])
    working_days = [d for d in sorted({r["start"][:10] for r in roots})
                    if datetime.fromisoformat(d).weekday() < 5]
    cutoff = working_days[-2] if len(working_days) >= 2 else ""
    for u in invited:
        n, seen = per_user.get(u["user"], 0), last.get(u["user"], "")
        if n < ACTIVE_MIN or seen < cutoff:
            why = ("never gave consent" if not u.get("consent") else "asked once" if n == 1
                   else f"{n} questions, last on {seen}")
            print(f"  {u['user']}  {u['role']:<38} {why}")
    return s


if __name__ == "__main__":
    main()
