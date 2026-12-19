"""M8.19 the first-hour watch: what to look at, every 10 minutes, right after the launch (or any change).

    python3 launch/first_hour.py                                  # launch day, from the first question
    python3 launch/first_hour.py --from 2027-01-13T09:30 --minutes 90   # any window (M8.26: the error morning)
    python3 launch/first_hour.py --dir <your folder>              # your own traces.jsonl

Rules of thumb (from budgets/budgets.yaml and the runbook): any error -> look now; p95 over 3 s -> look;
a guardrail block -> read it (false block?); a refusal -> read it (missing policy?); Rs per question over 0.015 -> look.
"""
import argparse
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from launch.usage_report import load, outcome  # noqa: E402
from tracing.dashboard import pct  # noqa: E402

P95_MS, RS_Q = 3000, 0.015


def window(roots, start, minutes, step=10):
    end = start + timedelta(minutes=minutes)
    seen, rows, flags = set(), [], []
    t = start
    while t < end:
        rs = [r for r in roots if t <= datetime.fromisoformat(r["start"]) < t + timedelta(minutes=step)]
        new = {r["user_id"] for r in rs} - seen
        seen |= new
        ok = [r["ms"] for r in rs if outcome(r) != "error"]
        p95 = pct(ok, 95) if ok else 0
        out = [outcome(r) for r in rs]
        rsq = sum(r["cost"].get("total_rs", 0) for r in rs) / len(rs) if rs else 0
        look = []
        if out.count("error"):
            look.append(f"{out.count('error')} error(s): provider? runbook 5")
        if p95 > P95_MS:
            look.append(f"p95 {p95 / 1000:.1f} s")
        for r in rs:
            if outcome(r) in ("blocked", "refused"):
                look.append(f"{outcome(r)}: '{r['input']['question'][:38]}'")
        if rsq > RS_Q:
            look.append(f"Rs {rsq:.4f} a question")
        rows.append((t.strftime("%H:%M"), len(rs), len(new), out.count("answered"), p95, rsq, look))
        flags += look
        t += timedelta(minutes=step)
    return rows, flags


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(ROOT / "data" / "launch"))
    ap.add_argument("--from", dest="start")
    ap.add_argument("--minutes", type=int, default=60)
    a = ap.parse_args(argv)
    roots, _, invited, _ = load(a.dir)
    start = datetime.fromisoformat(a.start + "+05:30") if a.start else \
        min(datetime.fromisoformat(r["start"]) for r in roots).replace(second=0, microsecond=0)
    rows, flags = window(roots, start, a.minutes)
    print(f"== Watch from {start:%a %d %b %Y %H:%M} for {a.minutes} minutes ({len(invited)} invited; course-made data)")
    print(f"  {'time':<7}{'questions':>10}{'new users':>11}{'answered':>10}{'p95':>8}{'Rs/q':>9}   look at")
    for t, n, new, ans, p95, rsq, look in rows:
        print(f"  {t:<7}{n:>10}{new:>11}{ans:>10}{p95 / 1000:>7.1f}s{rsq:>9.4f}   {'; '.join(look) or '-'}")
    print("\n" + ("ALL CLEAR: nothing to look at in this window." if not flags else
                  f"{len(flags)} thing(s) to look at. Read those traces (tracing/view.py), then decide: fix, roll back, or "
                  "write it in the change log as known."))
    return rows, flags


if __name__ == "__main__":
    main()
