import os

from sync import reconcile


def test_crash_resume_and_no_duplicates(mocks, tmp_path):
    db = str(tmp_path / "state.db")
    mocks.admin("reset", {"seed": True})
    try:
        reconcile.run(db, crash_after=60, log=lambda *a: None)
    except SystemExit:
        pass
    totals = reconcile.run(db, log=lambda *a: None)
    assert totals["checked"] == 120 and totals["found"] == 114 and totals["fixed"] == 6
    assert mocks.admin("state")["contacts"] == 120
    again = reconcile.run(db, log=lambda *a: None)       # a second run changes nothing
    assert again["fixed"] == 0 and mocks.admin("state")["contacts"] == 120


def test_holding_place_alerts_once(mocks, tmp_path):
    db = str(tmp_path / "state.db")
    mocks.admin("reset", {"seed": True})
    reconcile.run(db, log=lambda *a: None)
    mocks.admin("set", {"crm_token_expired": True})
    from common.http import call
    call("POST", os.environ["BASE_URL"] + "/forms/submissions", {"id": "F-X1", "submittedAt": "2026-12-02T23:00:00+05:30",
         "name": "Gopika Menon", "phone": "9447012121", "email": "g@example.in", "course": "Python Basics"})
    for _ in range(4):
        reconcile.run(db, log=lambda *a: None)
    alerts = [m for m in mocks.admin("state")["slack"] if m["text"].startswith("ALERT")]
    assert len(alerts) == 1
    mocks.admin("set", {"crm_token_expired": False})
