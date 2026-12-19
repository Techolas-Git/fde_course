"""Replay the centre's last 60 days of enquiries (300, course-made) through the EXCELLENT version: the evidence
behind the sample executive presentation. Real numbers from this run; the joining rate cannot be measured
until real enquirers use it (the presentation says so).

    python3 sample_capstone/replay.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "shared")]
from sample_capstone.excellent.platform import Platform   # noqa: E402
from sample_capstone.excellent import guards              # noqa: E402
from sample_capstone.system import CASE, baseline         # noqa: E402


def main():
    p = Platform()
    rows = CASE.table("enquiries")
    out = [p.handle(e["message"], e["contact_code"]) for e in rows]
    n = len(out)
    promises = sum(bool(guards.check_reply(r["reply"])) for r in out)
    pending = sum(r["followup_status"] == "pending_approval" for r in out)
    asked = sum(bool(r["need"]) for r in out)
    cost = sum(r["cost_rs"] for r in out)
    lat = sorted(r["latency_ms"] for r in out)
    res = {
        "enquiries replayed": n,
        "answered at once (no waiting for a counsellor)": f"{n}/{n}",
        "replies with a promise": promises,
        "asked for missing details": f"{asked}/{n}",
        "follow-up drafts waiting for a counsellor": f"{pending}/{n}",
        "model cost for 60 days (Rs)": round(cost, 2),
        "model cost per month at this volume (Rs)": round(cost / 2, 2),
        "p95 latency (ms, course model; a real model adds about 1-2 s)": lat[int(0.95 * (n - 1))],
        "baseline: median hours to first reply": baseline()["median hours to first reply"],
        "baseline: joined, replied within 1 h vs after 6 h": baseline()["joined: replied within 1 h vs after 6 h"],
    }
    if "--json" in sys.argv:
        print(json.dumps(res, indent=1))
    else:
        for k, v in res.items():
            print(f"{k:62} {v}")


if __name__ == "__main__":
    main()
