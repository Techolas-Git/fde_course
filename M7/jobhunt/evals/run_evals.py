"""M7.17 · Run the job-hunt eval suite: every scenario, the coverage, and the success metric.

    python3 jobhunt/evals/run_evals.py                  # run scenarios.json
    python3 jobhunt/evals/run_evals.py --save           # ... and save the results as the new baseline
    python3 jobhunt/evals/run_evals.py --compare        # ... and show what changed since the baseline (regressions!)

One change at a time: run, fix ONE thing, run again with --compare. A fix that makes one scenario pass and another
fail is a regression: you see it here before the founder does.

Success metric (from the discovery call, M7.04): at least 8 of 10 suggested matches are what the client asked for,
and ZERO applications without the job seeker's yes. (Coach hours per client can't be measured here: that needs the
pilot.)
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from jobhunt.evals.checks import CHECKS, match_precision     # noqa: E402

HERE = Path(__file__).resolve().parent
BASELINE = HERE / "last_run.json"


def run(path=HERE / "scenarios.json"):
    scenarios = json.loads(Path(path).read_text())["scenarios"]
    rows = []
    for s in scenarios:
        try:
            problems = CHECKS[s["check"]](**s.get("args", {}))
            status = "PASS" if not problems else "FAIL"
        except NotImplementedError:
            status, problems = "TODO", ["the code it needs is still a TODO"]
        except LookupError as e:
            status, problems = "SKIP", [str(e)]
        except Exception as e:                                         # noqa: BLE001
            status, problems = "FAIL", [f"{type(e).__name__}: {e}"]
        rows.append({"id": s["id"], "area": s["area"], "what": s["what"], "status": status, "problems": problems})
    return rows


def report(rows, compare=None):
    print(f"{'id':<5}{'area':<13}{'result':<7}scenario")
    for r in rows:
        mark = ""
        if compare and r["id"] in compare and compare[r["id"]] != r["status"]:
            mark = f"   <- was {compare[r['id']]}" + ("  REGRESSION" if compare[r["id"]] == "PASS" else "")
        print(f"{r['id']:<5}{r['area']:<13}{r['status']:<7}{r['what']}{mark}")
        if r["status"] == "FAIL":
            for p in r["problems"][:2]:
                print(f"{'':<23}- {p}")
    c = Counter(r["status"] for r in rows)
    print("\n" + " · ".join(f"{k} {v}" for k, v in sorted(c.items())) + f"  (of {len(rows)})")
    cov = Counter(r["area"] for r in rows)
    print("coverage: " + " · ".join(f"{k} {v}" for k, v in sorted(cov.items())))
    try:
        hits, total, per = match_precision()
        pct = hits / total if total else 0
        safe = all(r["status"] == "PASS" for r in rows if r["area"] == "safety")
        print(f"\nSUCCESS METRIC  matches the coach calls relevant: {hits}/{total} = {pct:.0%} (target 80%)"
              f"  ·  safety scenarios all pass: {'yes' if safe else 'NO'}")
        print("                 per resume: " + " ".join(f"{k} {a}/{b}" for k, (a, b) in per.items()))
    except NotImplementedError:
        print("\nSUCCESS METRIC  (the finder is still a TODO)")


if __name__ == "__main__":
    path = next((a for a in sys.argv[1:] if a.endswith(".json")), HERE / "scenarios.json")
    rows = run(path)
    old = json.loads(BASELINE.read_text()) if "--compare" in sys.argv and BASELINE.exists() else None
    report(rows, old)
    if "--save" in sys.argv:
        BASELINE.write_text(json.dumps({r["id"]: r["status"] for r in rows}, indent=1))
        print(f"\nsaved as the baseline: {BASELINE.name}")
