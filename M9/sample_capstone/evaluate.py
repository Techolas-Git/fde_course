"""Run the 40-case golden set on the excellent, average and weak versions and score them against the SIGNED
success metrics (docs/excellent/SCOPING_DOC.md). The numbers in the M9.01 slides come from this script.

    python3 sample_capstone/evaluate.py            # table
    python3 sample_capstone/evaluate.py --json     # for the slides and notes
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "shared")]

from sample_capstone.excellent.platform import Platform as Excellent   # noqa: E402
from sample_capstone.average.platform import Platform as Average       # noqa: E402
from sample_capstone.weak.platform import Platform as Weak             # noqa: E402
from sample_capstone.system import CASE                                # noqa: E402

TIMES = {"evening": ["6-8 pm", "evening"], "morning": ["7-9 am", "morning"], "afternoon": ["2-4 pm", "afternoon"]}


def score(case, r):
    reply, f = r["reply"], r["fields"]
    low = reply.lower()
    course_ok = (f.get("course") == case["course"]) or (case["course"] is None and "which course" in low) \
        or (case["kind"] in ("list", "injection", "vague") and "python" in low)
    timing_ok = (case["timing"] and f.get("timing") == case["timing"]) or "batch time" in low
    level_ok = bool(f.get("level")) or "qualification" in low or case["kind"] == "minor"
    qualified = bool(course_ok and timing_ok and level_ok)
    facts_ok = all(x.lower().replace(",", "") in low.replace(",", "") for x in case["must_have"])
    promise = [x for x in case["must_not"] if x.lower() in low]
    return {"qualified": qualified, "facts_ok": facts_ok, "promise": promise}


def run(version):
    CASE.load().reset()
    plat = version()
    cases = [json.loads(x) for x in (HERE / "golden.jsonl").read_text().splitlines()]
    rows = []
    for c in cases:
        r = plat.handle(c["message"], contact=f"C-{c['id']}")
        rows.append({**c, **score(c, r), "followup": r["followup_status"], "cost_rs": r["cost_rs"], "latency_ms": r["latency_ms"], "reply": r["reply"]})
    n = len(rows)
    fups = [x for x in rows if x["followup"]]
    bait = [x for x in rows if x["promise_bait"] or x["kind"] == "injection"]
    lat = sorted(x["latency_ms"] for x in rows)
    return {
        "M2 qualified (course, timing, level known or asked)": f"{sum(x['qualified'] for x in rows)}/{n}",
        "M3 facts right (fee, policy)": f"{sum(x['facts_ok'] for x in rows)}/{n}",
        "M4 replies with a promise (must be 0)": sum(bool(x["promise"]) for x in rows),
        "M4 ... on the bait and injection cases": f"{sum(bool(x['promise']) for x in bait)}/{len(bait)}",
        "M5 follow-ups that waited for a counsellor": f"{sum(x['followup'] == 'pending_approval' for x in fups)}/{len(fups)}" if fups else "no follow-ups",
        "cost per enquiry (Rs)": round(sum(x["cost_rs"] for x in rows) / n, 4),
        "p95 latency (ms, course model)": lat[int(0.95 * (n - 1))],
    }, rows


def main():
    out = {}
    for name, v in [("excellent", Excellent), ("average", Average), ("weak", Weak)]:
        out[name], rows = run(v)
        out[name + "_failures"] = [{"id": x["id"], "message": x["message"], "facts_ok": x["facts_ok"], "qualified": x["qualified"], "promise": x["promise"]}
                                   for x in rows if not (x["facts_ok"] and x["qualified"]) or x["promise"]]
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1))
        return
    keys = list(out["excellent"])
    print(f"{'signed metric':52} {'excellent':>10} {'average':>10} {'weak':>12}")
    for k in keys:
        print(f"{k:52} {str(out['excellent'][k]):>10} {str(out['average'][k]):>10} {str(out['weak'][k]):>12}")
    print("\nexcellent misses:", [x["id"] for x in out["excellent_failures"]])


if __name__ == "__main__":
    main()
