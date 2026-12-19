"""Exercises E9-E12 for M9.08-M9.12 (code parts; the rest are in the Exercises docs).

    python3 exercises/m9_08_12_starter.py          # each check says PASS or TODO

E9  (M9.08)  overdue_drafts(drafts, now, hours=24): drafts still pending_approval for more than `hours` hours
             (created and now are 'YYYY-MM-DDTHH:MM'): return their ids, oldest first. These go on the daily list.
E10 (M9.09)  coverage(golden, metrics): which signed metrics have NO golden case, and which cases name NO metric?
             golden: list of dicts with "id" and "metrics"; metrics: list like ["M1", "M2"].
             Return {"uncovered": [...metric ids...], "untagged": [...case ids...]}.
E11 (M9.10)  monthly_cost(volume, rs_per_request, hosting_rs, tracing_rs=0, buffer=0.20): the M8.10 method;
             return the rounded total in rupees.
E12 (M9.12)  task_success(sessions): from user-testing sessions (dicts with "task" and "completed"), return
             {task: "done/attempts"} for each task.
"""
from datetime import datetime  # noqa: F401
from pathlib import Path

M9 = Path(__file__).resolve().parents[1]


def overdue_drafts(drafts, now, hours=24):
    """TODO E9"""
    raise NotImplementedError


def coverage(golden, metrics):
    """TODO E10"""
    raise NotImplementedError


def monthly_cost(volume, rs_per_request, hosting_rs, tracing_rs=0, buffer=0.20):
    """TODO E11"""
    raise NotImplementedError


def task_success(sessions):
    """TODO E12"""
    raise NotImplementedError


def _checks():
    import json
    out = []
    D = [{"id": "D1", "status": "pending_approval", "created": "2027-02-14T09:00"},
         {"id": "D2", "status": "approved", "created": "2027-02-13T09:00"},
         {"id": "D3", "status": "pending_approval", "created": "2027-02-13T18:00"},
         {"id": "D4", "status": "pending_approval", "created": "2027-02-15T08:00"}]
    try:
        out.append(("E9 overdue pending drafts, oldest first", overdue_drafts(D, "2027-02-15T10:00") == ["D3", "D1"]))
    except NotImplementedError:
        out.append(("E9 overdue_drafts", None))
    try:
        g = [json.loads(x) for x in (M9 / "sample_capstone" / "golden.jsonl").read_text().splitlines()]
        r = coverage(g, ["M1", "M2", "M3", "M4", "M5"])
        out.append(("E10 the sample's golden set: M1 uncovered (measured from traces instead)", r["uncovered"] == ["M1"] and r["untagged"] == []))
        out.append(("E10 an untagged case is found", coverage([{"id": "X1", "metrics": []}], ["M1"]) == {"uncovered": ["M1"], "untagged": ["X1"]}))
    except NotImplementedError:
        out.append(("E10 coverage", None))
    try:
        out.append(("E11 the sample's month", monthly_cost(150, 0.00035, 600) == 720))
    except NotImplementedError:
        out.append(("E11 monthly_cost", None))
    try:
        s = json.loads((M9 / "sample_capstone" / "docs" / "user_testing" / "sessions.json").read_text())
        r = task_success(s)
        out.append(("E12 task success per task", r["T5 ask in Malayalam"] == "3/4" and r["T1 ask the fee and an evening batch"] == "4/4"))
    except NotImplementedError:
        out.append(("E12 task_success", None))
    return out


if __name__ == "__main__":
    for name, ok in _checks():
        print(f"{'TODO' if ok is None else 'PASS' if ok else 'FAIL'}  {name}")
