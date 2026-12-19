"""M4.07 lab: pull bookings out of 15 English, Malayalam and Manglish messages, and SCORE the result.

    python3 structured_demos/booking_lab.py                                  # replay, hosted sample
    LLM_MODEL=local python3 structured_demos/booking_lab.py                  # replay, local-model sample
    LLM_PROVIDER=claude python3 structured_demos/booking_lab.py              # a real model (needs a key)
    LLM_PROVIDER=ollama LLM_MODEL=qwen3:4b python3 structured_demos/booking_lab.py

5 fields are scored per message (date, time, party_size, name, phone) = 75 in all.
"""
import json
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from llm import get_client
from llm.pricing import cost_inr, rupees
from structured import ExtractionFailed
from structured.dates import booking_problems
from structured.tasks import LAB_TODAY, extract_booking

FIELDS = ("date", "time", "party_size", "name", "phone")


def load():
    with open(os.path.join(ROOT, "data", "booking_messages_15.jsonl"), encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def as_plain(b):
    """Pydantic object -> the same plain strings as the expected answers."""
    return {"date": b.date.isoformat() if b.date else None, "time": b.time.strftime("%H:%M") if b.time else None,
            "party_size": b.party_size, "name": b.name, "phone": b.phone}


def same(field, got, want):
    if field == "name" and got and want:
        return got.strip().lower() == want.strip().lower()
    return got == want


def run(llm, rows, today=LAB_TODAY, verbose=True):
    right_fields, perfect, retries, failed, rupee, secs, results = 0, 0, 0, 0, 0.0, [], []
    for row in rows:
        try:
            ex = extract_booking(llm, row["text"], today, log=(lambda m: print(f"  #{row['id']:<2}{m}")) if verbose else (lambda *_: None))
        except ExtractionFailed as e:
            failed += 1
            print(f"  #{row['id']:<2} FAILED after retry: {e.errors}")
            results.append((row, None))
            continue
        retries += ex.attempts - 1
        rupee += sum(cost_inr(r.model, r.input_tokens, r.output_tokens) for r in ex.replies)
        secs.append(sum(r.seconds for r in ex.replies))
        got = as_plain(ex.value)
        wrong = [f for f in FIELDS if not same(f, got[f], row["expected"][f])]
        right_fields += len(FIELDS) - len(wrong)
        perfect += not wrong
        results.append((row, got))
        if verbose:
            mark = "OK  " if not wrong else "MISS"
            detail = "" if not wrong else "  " + ", ".join(f"{f}: got {got[f]} want {row['expected'][f]}" for f in wrong)
            print(f"{mark} #{row['id']:<2} {row['lang']:<8} {got['date']} {got['time']} x{got['party_size']}{detail}")
        for p in booking_problems(ex.value, today):
            if "missing" not in p:
                print(f"       check: {p}")
    n = len(rows)
    print(f"\nFields right: {right_fields}/{n * len(FIELDS)} ({right_fields / (n * len(FIELDS)):.0%}) · "
          f"messages fully right: {perfect}/{n} · retries used: {retries} · failed: {failed}")
    if secs:
        print(f"Cost for the set: {rupees(rupee)} · median time per message: {statistics.median(secs):.2f} s")
    return right_fields, perfect, results


if __name__ == "__main__":
    llm = get_client(os.getenv("LLM_PROVIDER", "replay"))
    print(f"Booking extraction lab · today = {LAB_TODAY} ({LAB_TODAY:%A}) IST · {llm.provider}/{llm.model}"
          + ("  [recorded SAMPLE replies]" if llm.provider == "replay" else ""))
    run(llm, load())
