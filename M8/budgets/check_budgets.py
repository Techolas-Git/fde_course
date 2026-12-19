"""Check latency and cost budgets against traces (M8.13). Exit 1 when a budget is broken (so CI or cron can alert).

    python3 budgets/check_budgets.py data/traces/hr_traces_sample.jsonl
    python3 budgets/check_budgets.py FILE --since 2026-12-14            # only requests from that day on
    python3 budgets/check_budgets.py FILE --alert                       # also send the alert (budgets/alert.py)

Percentiles, not averages: an average of 1.3 s can hide one person in twenty waiting 4 s.
"""
import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tracing.dashboard import pct  # noqa: E402
from tracing.tracer import load, root_of  # noqa: E402


def requests(traces, route="/ask", since=None, until=None):
    out = []
    for obs in traces.values():
        r = root_of(obs)
        if (r.get("metadata") or {}).get("route") != route:
            continue
        day = r["start"][:10]
        if (since and day < since) or (until and day > until):
            continue
        stages = {o["name"]: o for o in obs if o["parent_id"] == r["id"]}
        model = stages.get("model", {})
        out.append({"ms": r["ms"] or 0, "rs": (r.get("cost") or {}).get("total_rs", 0), "error": r["level"] == "ERROR",
                    "day": day, "prompt": (r.get("metadata") or {}).get("prompt", "-"),
                    "stage_ms": {k: v["ms"] or 0 for k, v in stages.items()}, "model": model.get("model"),
                    "tin": (model.get("usage") or {}).get("input", 0), "tout": (model.get("usage") or {}).get("output", 0)})
    return out


def check(reqs, budget):
    """-> list of (name, budget, measured, ok)   (exercise E15 writes the core of this)"""
    ms = [r["ms"] for r in reqs if not r["error"]]
    n = len(reqs)
    return [("p50 latency (ms)", budget["p50_ms"], pct(ms, 50), pct(ms, 50) <= budget["p50_ms"]),
            ("p95 latency (ms)", budget["p95_ms"], pct(ms, 95), pct(ms, 95) <= budget["p95_ms"]),
            ("Rs per request (avg)", budget["rs_per_request"], sum(r["rs"] for r in reqs) / n,
             sum(r["rs"] for r in reqs) / n <= budget["rs_per_request"]),
            ("error rate", budget["error_rate"], sum(r["error"] for r in reqs) / n,
             sum(r["error"] for r in reqs) / n <= budget["error_rate"])]


def where_the_time_goes(reqs, stage_budget):
    ok = [r for r in reqs if not r["error"]]
    cut = pct([r["ms"] for r in ok], 95)
    slow = [r for r in ok if r["ms"] >= cut]
    lines = [f"Where the time goes in the slowest 5% ({len(slow)} requests, {cut:.0f} ms and up):"]
    for st, b in stage_budget.items():
        vals = [r["stage_ms"].get(st, 0) for r in slow]
        share = sum(vals) / max(1, sum(r["ms"] for r in slow))
        p95_all = pct([r["stage_ms"].get(st, 0) for r in ok], 95)
        lines.append(f"  {st:<16} {share:>4.0%} of their time · p95 of this step {p95_all:>6.0f} ms (budget {b}) "
                     f"{'ok' if p95_all <= b else 'OVER'}")
    big = sum(r["model"] == "course-large" for r in slow) / max(1, len(slow))
    lines.append(f"  bigger model in the slow 5%: {big:.0%} (in all requests: "
                 f"{sum(r['model'] == 'course-large' for r in ok) / len(ok):.0%})")
    return lines


def by_group(reqs, key):
    groups = {}
    for r in reqs:
        groups.setdefault(r[key], []).append(r)
    lines = []
    for g in sorted(groups):
        rs = groups[g]
        ok = [r["ms"] for r in rs if not r["error"]]
        lines.append(f"  {g:<13} {len(rs):>5} req  p50 {pct(ok, 50):>5.0f}  p95 {pct(ok, 95):>5.0f} ms  "
                     f"Rs/req {sum(r['rs'] for r in rs) / len(rs):.4f}  tokens in {sum(r['tin'] for r in rs) / len(rs):>5.0f}"
                     f"  out {sum(r['tout'] for r in rs) / len(rs):>3.0f}")
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--budgets", default=str(ROOT / "budgets" / "budgets.yaml"))
    ap.add_argument("--alert", action="store_true")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(a.budgets).read_text())
    reqs = requests(load(a.file), "/ask", a.since, a.until)
    span = f"{reqs[0]['day']} to {reqs[-1]['day']}" if reqs else "-"
    days = sorted({r["day"] for r in reqs})
    print(f"/ask · {len(reqs)} requests · {days[0]} to {days[-1]}" if reqs else "no requests")
    res = check(reqs, cfg["/ask"])
    for name, b, m, ok in res:
        fmt = (lambda v: f"{v:.0f}") if "ms" in name else ((lambda v: f"{v:.4f}") if "Rs" in name else (lambda v: f"{v:.1%}"))
        print(f"  {name:<22} budget {fmt(b):>7}   measured {fmt(m):>7}   {'ok' if ok else 'BROKEN'}")
    ms_ok = [r["ms"] for r in reqs if not r["error"]]
    print(f"  (average {sum(ms_ok) / len(ms_ok):.0f} ms: an average hides the slow ones, so budgets use p50 and p95)")
    broken = [n for n, b, m, ok in res if not ok]
    print("\n".join(where_the_time_goes(reqs, cfg["stages"])))
    print("By prompt version (a release is the first suspect):")
    print("\n".join(by_group(reqs, "prompt")))
    if broken:
        msg = (f"HR assistant /ask budget broken ({span}): " + "; ".join(
            f"{n} {m:.4g} > {b:g}" for n, b, m, ok in res if not ok) + ". See budgets/check_budgets.py output.")
        print("\nALERT: " + msg)
        if a.alert:
            from budgets.alert import send
            print(send(msg))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
