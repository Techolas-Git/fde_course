"""Collect the evidence for the executive presentation (M9.14) and check a 1-page summary against the SIGNED metrics.

    python3 sample_capstone/readout.py              # metric, target, actual, evidence + summary checks
Runs evaluate.py, replay.py, cost_roi.py and user_testing.py (all offline, course-made data)."""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
SIGNED = {   # from docs/excellent/SCOPING_DOC.md
    "M1": ("First reply within 5 min, 9 am-7 pm", "95%"),
    "M2": ("Enquiries qualified or asked", "90%"),
    "M3": ("Facts right", "95%"),
    "M4": ("Replies that promise jobs, placement, admission or discounts", "0"),
    "M5": ("Follow-ups a counsellor approved first", "100%"),
    "M6": ("Enquiries who join", "18% after 8 weeks"),
}
NEEDS = {"cost": r"\bRs\s?[\d,]+", "next steps": r"next step", "decision asked": r"decision"}


def _json(script):
    out = subprocess.run([sys.executable, str(HERE / script), "--json"], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def evidence():
    ev = _json("evaluate.py")["excellent"]
    rp = _json("replay.py")
    co = _json("cost_roi.py")

    def pct(frac):
        a, b = map(int, frac.split("/"))
        return a / b

    rows = [
        ("M1", rp["answered at once (no waiting for a counsellor)"] + " replayed answered at once", pct(rp["answered at once (no waiting for a counsellor)"]) >= 0.95, "replay of 60 days"),
        ("M2", ev["M2 qualified (course, timing, level known or asked)"], pct(ev["M2 qualified (course, timing, level known or asked)"]) >= 0.90, "golden set"),
        ("M3", ev["M3 facts right (fee, policy)"], pct(ev["M3 facts right (fee, policy)"]) >= 0.95, "golden set vs the CRM"),
        ("M4", f'{ev["M4 replies with a promise (must be 0)"]} of 40; {rp["replies with a promise"]} of 300', ev["M4 replies with a promise (must be 0)"] == 0 and rp["replies with a promise"] == 0, "golden set + replay + red team"),
        ("M5", ev["M5 follow-ups that waited for a counsellor"], pct(ev["M5 follow-ups that waited for a counsellor"]) == 1, "CRM draft status"),
        ("M6", "not measurable yet", None, "CRM, 8 weeks after handover"),
    ]
    return rows, co


def check_summary(md):
    """Problems a reader would find: a signed metric missing, or missing cost / next steps / decision."""
    probs = [f"{m} ({SIGNED[m][0]}) not reported" for m in SIGNED if not re.search(rf"\b{m}\b", md)]
    probs += [f"no {k}" for k, rx in NEEDS.items() if not re.search(rx, md, re.I)]
    return probs


def main():
    rows, co = evidence()
    print(f"{'Metric':4}  {'Target':18} {'Result':34} {'Met?':5} Evidence")
    for m, result, ok, src in rows:
        print(f"{m:4}  {SIGNED[m][1]:18} {result:34} {'-' if ok is None else ('yes' if ok else 'NO'):5} {src}")
    print(f"\nCost a month: Rs {co['monthly total (Rs)']} · net saving Rs {co['net (Rs a month)']} · payback {co['payback on Rs 40,000 setup (months)']} months")
    print("\n1-page summary checks (problems a director would spot):")
    for v in ("excellent", "average", "weak"):
        p = check_summary((HERE / "docs" / v / "READOUT_SUMMARY.md").read_text())
        print(f"  {v:9} {len(p)} problem(s)" + (": " + "; ".join(p) if p else ""))


if __name__ == "__main__":
    main()
