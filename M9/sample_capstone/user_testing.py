"""Summarise the sample's user-testing sessions (M9.12): course-made log of 4 persona users x their tasks, run on
the deployed excellent version. Task success, time, errors and issues, and what to fix before handover.

    python3 sample_capstone/user_testing.py
"""
import json
import sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent


def summarise(sessions):
    by_task = {}
    for s in sessions:
        by_task.setdefault(s["task"], []).append(s)
    rows = []
    for t, ss in sorted(by_task.items()):
        rows.append({"task": t, "people": len(ss), "completed": sum(s["completed"] for s in ss),
                     "median_seconds": median(s["seconds"] for s in ss), "errors": sum(s["errors"] for s in ss)})
    issues = [f"{s['person']} ({s['role']}), {s['task'][:2]}: {s['note']}" for s in sessions if s["errors"] and s["note"]]
    return {"sessions": len(sessions), "people": len({s["person"] for s in sessions}),
            "task success": f"{sum(s['completed'] for s in sessions)}/{len(sessions)}", "by_task": rows, "issues": issues}


def main():
    r = summarise(json.loads((HERE / "docs" / "user_testing" / "sessions.json").read_text()))
    if "--json" in sys.argv:
        print(json.dumps(r, indent=1))
        return
    print(f"{r['people']} people, {r['sessions']} task attempts, task success {r['task success']}\n")
    print(f"{'task':42} {'done':>6} {'median s':>9} {'errors':>7}")
    for x in r["by_task"]:
        print(f"{x['task']:42} {x['completed']}/{x['people']:<4} {x['median_seconds']:>9} {x['errors']:>7}")
    print("\nIssues (each becomes a fix, a golden case or a known limit):")
    for i in r["issues"]:
        print(" -", i)


if __name__ == "__main__":
    main()
