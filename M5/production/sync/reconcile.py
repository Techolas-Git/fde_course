"""Daily reconciliation job: website form submissions (the source of truth) vs CRM contacts.

Webhooks miss things (an outage, a 429 during an ad rush, a bug). This job checks and repairs:
  1. Read form submissions page by page, starting after the saved CHECKPOINT (a cursor).
  2. For each one, look the person up in the CRM by normalised phone.
  3. Missing? Upsert them (safe to repeat, so a re-run can't create duplicates).
  4. A submission that fails is remembered and retried first on the next run.
     After MAX_TRIES failed runs it moves to the HOLDING PLACE and the owner gets ONE alert.
  5. Save the checkpoint (cursor + running counts) after every page, in one transaction.
     If the job crashes, the next run resumes from the last saved page.
  6. Post a short reconciliation report to Slack (or email, if Slack is down).

Run:   python3 sync/reconcile.py                  # normal run
       python3 sync/reconcile.py --crash-after 60 # simulate a crash after 60 submissions
       python3 sync/reconcile.py --fresh          # forget the checkpoint and start again
"""
import argparse
import json
import os
import sqlite3
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import clients  # noqa: E402
from common.phone import normalise_phone  # noqa: E402
from errors.retry import with_retry  # noqa: E402

MAX_TRIES = 3
OPS_CHANNEL = "#admissions-ops"
OWNER_EMAIL = "automation-owner@example.in"


def open_state(path):
    db = sqlite3.connect(path)
    db.executescript("""
      CREATE TABLE IF NOT EXISTS sync_state (name TEXT PRIMARY KEY, cursor TEXT, totals TEXT, updated_at TEXT);
      CREATE TABLE IF NOT EXISTS failures (sub_id TEXT PRIMARY KEY, payload TEXT, tries INTEGER, last_error TEXT);
      CREATE TABLE IF NOT EXISTS holding (sub_id TEXT PRIMARY KEY, payload TEXT, reason TEXT, parked_at TEXT, alerted INTEGER DEFAULT 0);
    """)
    return db


def load_checkpoint(db):
    row = db.execute("SELECT cursor, totals FROM sync_state WHERE name='form_to_crm'").fetchone()
    zero = {"checked": 0, "found": 0, "fixed": 0, "failed": 0, "parked": 0, "fixed_ids": []}
    return (row[0], json.loads(row[1])) if row else (None, zero)


def save_checkpoint(db, cursor, totals):
    db.execute("INSERT INTO sync_state VALUES ('form_to_crm', ?, ?, ?) ON CONFLICT(name) DO UPDATE SET "
               "cursor=excluded.cursor, totals=excluded.totals, updated_at=excluded.updated_at",
               (cursor, json.dumps(totals), time.strftime("%Y-%m-%dT%H:%M:%S")))
    db.commit()


def check_one(db, sub, totals, log):
    """Make sure one submission is in the CRM. Returns 'found', 'fixed' or 'failed'."""
    phone = normalise_phone(sub["phone"])
    try:
        if not phone:
            raise ValueError(f"bad phone number {sub['phone']!r}")
        hit = with_retry(lambda: clients.crm_search_phone(phone), tries=3, base=0.2)
        if hit["total"] > 0:
            result = "found"
        else:
            first, _, last = sub["name"].partition(" ")
            props = {"email": sub["email"], "firstname": first, "lastname": last, "course_interest": sub["course"],
                     "source_id": sub["id"], "lead_source": "reconciliation"}
            with_retry(lambda: clients.crm_upsert(phone, props), tries=3, base=0.2)
            result = "fixed"
            totals["fixed_ids"].append(sub["id"])
            log(f"  fixed  {sub['id']}  {sub['name']} ({phone}) was missing from the CRM")
        db.execute("DELETE FROM failures WHERE sub_id=?", (sub["id"],))
        totals[result] += 1
        return result
    except Exception as err:  # noqa: BLE001
        row = db.execute("SELECT tries FROM failures WHERE sub_id=?", (sub["id"],)).fetchone()
        tries = (row[0] if row else 0) + 1
        db.execute("INSERT INTO failures VALUES (?,?,?,?) ON CONFLICT(sub_id) DO UPDATE SET tries=excluded.tries, "
                   "last_error=excluded.last_error", (sub["id"], json.dumps(sub), tries, str(err)[:200]))
        if tries >= MAX_TRIES:
            db.execute("INSERT OR IGNORE INTO holding (sub_id, payload, reason, parked_at) VALUES (?,?,?,?)",
                       (sub["id"], json.dumps(sub), str(err)[:200], time.strftime("%Y-%m-%dT%H:%M:%S")))
            db.execute("DELETE FROM failures WHERE sub_id=?", (sub["id"],))
            totals["parked"] += 1
            log(f"  parked {sub['id']} after {tries} failed runs: {str(err)[:70]}")
        else:
            totals["failed"] += 1
            log(f"  failed {sub['id']} (run {tries} of {MAX_TRIES}): {str(err)[:70]}")
        return "failed"


def notify(text):
    """Slack first; if Slack is down, email the owner so the message is never lost."""
    try:
        with_retry(lambda: clients.slack_post(OPS_CHANNEL, text), tries=3, base=0.2)
        return "slack"
    except Exception:  # noqa: BLE001
        clients.email_send(OWNER_EMAIL, "Lead automation report (Slack unavailable)", text)
        return "email"


def crm_total():
    n, after = 0, None
    while True:
        page = with_retry(lambda: clients.crm_list(after=after), tries=3, base=0.2)
        n += len(page["results"])
        after = page.get("paging", {}).get("next", {}).get("after")
        if not after:
            return n


def run(state_path, page_size=25, crash_after=None, log=print):
    db = open_state(state_path)
    try:
        return _run(db, page_size, crash_after, log)
    except BaseException:
        db.rollback()  # like a real crash: anything after the last saved page is forgotten (and redone next run)
        raise
    finally:
        db.close()


def _run(db, page_size, crash_after, log):
    cursor, totals = load_checkpoint(db)
    log(f"start: checkpoint = {cursor or '(none: first run)'}")
    # 1. retry last run's failures first, so moving the cursor on never loses them
    for (payload,) in db.execute("SELECT payload FROM failures").fetchall():
        totals["checked"] += 1
        check_one(db, json.loads(payload), totals, log)
    db.commit()
    seen = 0
    while True:
        page = with_retry(lambda: clients.forms_page(after=cursor, limit=page_size), tries=3, base=0.2)
        for sub in page["results"]:
            seen += 1
            if crash_after and seen > crash_after:
                log(f"CRASH (simulated) after {crash_after} submissions. Checkpoint is at the last finished page.")
                raise SystemExit(1)
            if db.execute("SELECT 1 FROM holding WHERE sub_id=?", (sub["id"],)).fetchone():
                continue
            totals["checked"] += 1
            check_one(db, sub, totals, log)
        nxt = page.get("paging", {}).get("next", {}).get("after")
        last = page["results"][-1] if page["results"] else None
        if last:
            cursor = nxt or f'{last["submittedAt"]}|{last["id"]}'
            save_checkpoint(db, cursor, totals)   # one transaction: cursor + counts + failures move together
            log(f"  page done: {len(page['results'])} checked, checkpoint -> {cursor.split('|')[1]}")
        if not nxt:
            break
    # 2. holding place: alert ONCE for newly parked items
    new = db.execute("SELECT sub_id, reason FROM holding WHERE alerted=0").fetchall()
    if new:
        notify(f"ALERT · reconciliation · {len(new)} enquiries moved to the holding place after {MAX_TRIES} failed runs\n"
               f"First reason: {new[0][1]}\nCheck first: the CRM credential in n8n, then run the sync again (runbook step 4)")
        db.execute("UPDATE holding SET alerted=1 WHERE alerted=0")
        db.commit()
    # 3. report: counts on both sides
    try:
        crm_n = crm_total()
    except Exception:  # noqa: BLE001
        crm_n = "unavailable"
    waiting = db.execute("SELECT COUNT(*) FROM holding").fetchone()[0]
    report = (f"Daily reconciliation · form -> CRM\n"
              f"Form submissions checked: {totals['checked']} · already in CRM: {totals['found']} · "
              f"fixed: {totals['fixed']} · failed (retry next run): {totals['failed']} · in holding place: {waiting}\n"
              f"CRM contacts now: {crm_n}")
    if totals["fixed_ids"]:
        report += "\nFixed: " + ", ".join(totals["fixed_ids"])
    via = notify(report)
    log(f"report sent by {via}:\n{report}")
    zero = {"checked": 0, "found": 0, "fixed": 0, "failed": 0, "parked": 0, "fixed_ids": []}
    save_checkpoint(db, cursor, zero)  # keep the cursor, start tomorrow's counts at zero
    return totals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.db"))
    ap.add_argument("--page-size", type=int, default=25)
    ap.add_argument("--crash-after", type=int)
    ap.add_argument("--fresh", action="store_true")
    a = ap.parse_args()
    if a.fresh and os.path.exists(a.state):
        os.remove(a.state)
    run(a.state, a.page_size, a.crash_after)


if __name__ == "__main__":
    main()
