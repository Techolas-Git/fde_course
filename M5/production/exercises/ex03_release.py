"""Exercise 3 (sync jobs): the holding place.

Part A (no code): with the mocks running, expire the CRM token, add 2 submissions and run the sync 3 times:
    curl -s -X POST localhost:8021/admin/set -d '{"crm_token_expired": true}'
    curl -s -X POST localhost:8021/forms/submissions -d @new_sub_1.json     (and new_sub_2.json)
    python3 sync/reconcile.py      # three times
  Expect: "failed (run 1 of 3)", "(run 2 of 3)", then "parked ... after 3 failed runs" and ONE alert in #admissions-ops.

Part B (code): after the token is fixed, a human releases the parked items so the next sync retries them.
TODO: release_holding(db_path) moves every row from `holding` back into `failures` (tries = 0) and returns how many.
"""
import sqlite3
import sys


def release_holding(db_path):
    raise NotImplementedError  # TODO


if __name__ == "__main__":
    print("released:", release_holding(sys.argv[1] if len(sys.argv) > 1 else "sync/state.db"))
