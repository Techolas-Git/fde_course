"""Which fix would bring /ask back inside its budget? Estimates from the traces themselves (M8.13).

    python3 budgets/whatif.py data/traces/hr_traces_sample.jsonl --since 2026-12-14

How: fit a straight line to the model step, ms = a + b x input tokens + c x output tokens (least squares on the
course-small calls), then replay every request with the change applied, keeping its own noise. These are ESTIMATES:
make the change, then let check_budgets.py on new traces decide.
"""
import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from budgets.check_budgets import requests  # noqa: E402
from tracing.dashboard import pct  # noqa: E402
from tracing.tracer import load, root_of  # noqa: E402

PRICE = {"course-small": (0.10, 0.50), "course-large": (2.0, 10.0)}
RATE = 93


def fit(reqs):
    """Least squares for ms = a + b*tin + c*tout (the 3x3 normal equations, solved by hand: no numpy needed)."""
    rows = [(1.0, r["tin"], r["tout"], r["stage_ms"]["model"]) for r in reqs
            if not r["error"] and r["model"] == "course-small"]
    A = [[sum(x[i] * x[j] for x in rows) for j in range(3)] for i in range(3)]
    y = [sum(x[i] * x[3] for x in rows) for i in range(3)]
    for c in range(3):                                   # Gaussian elimination
        piv = max(range(c, 3), key=lambda r: abs(A[r][c]))
        A[c], A[piv], y[c], y[piv] = A[piv], A[c], y[piv], y[c]
        for r in range(3):
            if r != c:
                f = A[r][c] / A[c][c]
                A[r] = [A[r][k] - f * A[c][k] for k in range(3)]
                y[r] -= f * y[c]
    return [y[i] / A[i][i] for i in range(3)]


def replay(reqs, coef, tin_scale=1.0, max_out=None, all_small=False, cached=None):
    a, b, c = coef
    ms, rs = [], []
    for i, r in enumerate(reqs):
        if r["error"]:
            continue
        if cached is not None and i in cached:
            ms.append(20.0)                                  # served from the gateway cache (M8.08)
            rs.append(0.0)
            continue
        tin = r["tin"] * tin_scale
        tout = min(r["tout"], max_out) if max_out else r["tout"]
        model = "course-small" if all_small else r["model"]
        m = r["stage_ms"]["model"]
        if all_small and r["model"] == "course-large":
            m /= 2.2
        m *= (a + b * tin + c * tout) / max(1.0, a + b * r["tin"] + c * r["tout"])
        ms.append(r["ms"] - r["stage_ms"]["model"] + m)
        pi, po = PRICE[model]
        rs.append((tin * pi + tout * po) / 1e6 * RATE)
    return pct(ms, 50), pct(ms, 95), sum(rs) / len(reqs)


def repeats(traces, since):
    """Requests whose exact question was already asked the same day: what a 24 h exact-match cache would serve."""
    seen, hits, order = set(), set(), []
    for obs in traces.values():
        r = root_of(obs)
        if (r.get("metadata") or {}).get("route") == "/ask" and (not since or r["start"][:10] >= since):
            order.append(r)
    for i, r in enumerate(order):
        key = (r["start"][:10], (r.get("input") or {}).get("question", "").lower())
        if key in seen:
            hits.add(i)
        seen.add(key)
    return hits


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--since")
    a = ap.parse_args(argv)
    budget = yaml.safe_load((ROOT / "budgets" / "budgets.yaml").read_text())["/ask"]
    traces = load(a.file)
    allreqs = requests(traces, "/ask")
    reqs = requests(traces, "/ask", a.since)
    coef = fit(allreqs)
    print(f"Model step, fitted on {sum(1 for r in allreqs if r['model'] == 'course-small' and not r['error'])} calls: "
          f"ms = {coef[0]:.0f} + {coef[1]:.2f} x tokens in + {coef[2]:.1f} x tokens out")
    old = [r for r in allreqs if r["prompt"] != reqs[0]["prompt"]]
    scale = (sum(r["tin"] for r in old) / len(old)) / (sum(r["tin"] for r in reqs) / len(reqs)) if old else 0.5
    cached = repeats(traces, a.since)
    rows = [("as it is now", {}),
            ("3 chunks again (tokens in like v3)", {"tin_scale": scale}),
            ("shorter answers (max 60 tokens out)", {"max_out": 60}),
            ("small model only (no hr-smart)", {"all_small": True}),
            (f"exact-match cache ({len(cached) / len(reqs):.0%} repeat)", {"cached": cached}),
            ("3 chunks + shorter answers", {"tin_scale": scale, "max_out": 60}),
            ("3 chunks + shorter + cache", {"tin_scale": scale, "max_out": 60, "cached": cached})]
    print(f"\n{'change (estimate)':<38}{'p50 ms':>8}{'p95 ms':>8}{'Rs/req':>9}   inside budget?")
    print(f"{'budget':<38}{budget['p50_ms']:>8}{budget['p95_ms']:>8}{budget['rs_per_request']:>9.4f}")
    for name, kw in rows:
        p50, p95, rs = replay(reqs, coef, **kw)
        ok = p50 <= budget["p50_ms"] and p95 <= budget["p95_ms"] and rs <= budget["rs_per_request"]
        print(f"{name:<38}{p50:>8.0f}{p95:>8.0f}{rs:>9.4f}   {'yes' if ok else 'no'}")
    ttft = [300 + coef[1] * r["tin"] * scale for r in reqs if not r["error"]]
    print(f"\nStreaming doesn't make the answer faster, but the first words appear sooner: with 3 chunks the p95 time "
          f"to the first token is about {pct(ttft, 95):.0f} ms.")
    print("The cache row assumes one cache per access group (M8.08): never share one person's answer with everyone.")
    print("Estimates only. Ship the change behind the eval gate (M8.11), then re-check budgets on new traces.")


if __name__ == "__main__":
    main()
