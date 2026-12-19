"""Exercise 1 (sync jobs): a sync that stops halfway and resumes from its checkpoint.

23 enquiries are copied in pages of 5. The job may crash part-way (--crash-after N).
Your job: make it RESUME from the last finished page instead of starting again.

TODO 1: load_checkpoint(): return the saved cursor (an index) from checkpoint.json, or 0 if there is none.
TODO 2: save_checkpoint(): write {"cursor": n} SAFELY: write to checkpoint.tmp, then os.replace() it onto
        checkpoint.json, so a crash in the middle of writing can never leave a half-written file.
Run:  python3 ex01_checkpoint.py --fresh --crash-after 12 ; python3 ex01_checkpoint.py
"""
import argparse
import json
import os

ITEMS = [f"enquiry-{i:02d}" for i in range(1, 24)]
CP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "checkpoint.json")
DONE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "copied.txt")


def load_checkpoint():
    return 0  # TODO 1


def save_checkpoint(cursor):
    pass  # TODO 2


def copy(item):
    with open(DONE, "a") as f:  # stands in for "upsert into the CRM": safe to repeat
        f.write(item + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--crash-after", type=int)
    ap.add_argument("--fresh", action="store_true")
    a = ap.parse_args()
    if a.fresh:
        for p in (CP, DONE):
            if os.path.exists(p):
                os.remove(p)
    cursor, n = load_checkpoint(), 0
    print(f"start at item {cursor + 1}")
    while cursor < len(ITEMS):
        page = ITEMS[cursor:cursor + 5]
        for item in page:
            n += 1
            if a.crash_after and n > a.crash_after:
                raise SystemExit(f"CRASH after {a.crash_after} items")
            copy(item)
        cursor += len(page)
        save_checkpoint(cursor)
        print(f"page done -> checkpoint {cursor}")
    lines = open(DONE).read().split()
    print(f"finished: {len(set(lines))} unique items copied, {len(lines)} copy calls (repeats are safe because copy is an upsert)")


if __name__ == "__main__":
    main()
