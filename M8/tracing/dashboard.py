"""Cost and latency per day from traces (M8.12, used again in M8.13). Langfuse's dashboards show the same.

    python3 tracing/dashboard.py data/traces/hr_traces_sample.jsonl
    python3 tracing/dashboard.py traces/traces.jsonl --route /ask
Percentiles are nearest-rank: p95 = the value 95% of requests are at or under.
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tracing.tracer import load, root_of  # noqa: E402


def pct(values, q):
    """Nearest-rank percentile (exercise E11). pct([..], 95) = the value 95% of requests are at or under."""
    if not values:
        return 0.0
    v = sorted(values)
    return v[max(0, math.ceil(q / 100 * len(v)) - 1)]


def per_day(traces, route=None):
    days = {}
    for obs in traces.values():
        r = root_of(obs)
        if route and (r.get("metadata") or {}).get("route") != route:
            continue
        d = days.setdefault(r["start"][:10], {"ms": [], "rs": [], "errors": 0})
        d["ms"].append(r["ms"] or 0)
        d["rs"].append((r.get("cost") or {}).get("total_rs", 0))
        d["errors"] += r["level"] == "ERROR"
    return days


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--route")
    a = ap.parse_args()
    days = per_day(load(a.file), a.route)
    print(f"{'day':<11}{'requests':>9}{'errors':>7}{'Rs total':>10}{'Rs/req':>8}{'avg ms':>8}{'p50 ms':>8}{'p95 ms':>8}")
    for day in sorted(days):
        d = days[day]
        n = len(d["ms"])
        print(f"{day:<11}{n:>9}{d['errors']:>7}{sum(d['rs']):>10.2f}{sum(d['rs']) / n:>8.4f}"
              f"{sum(d['ms']) / n:>8.0f}{pct(d['ms'], 50):>8.0f}{pct(d['ms'], 95):>8.0f}")
