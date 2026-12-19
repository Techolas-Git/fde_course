"""M8.04 demo: the ingestion queue, failures included.
    python3 jobs/demo.py                         in memory, on a pretend clock (instant)
    python3 jobs/demo.py --redis redis://localhost:6379/0     a real Redis, real waits (base 0.2 s)
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json
import sys
import time

from jobs import jobq  # noqa: E402
from jobs.ingest import FlakyEmbedder, make_handler
from jobs.store import MemoryStore, RedisStore


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def main(argv):
    real = "--redis" in argv
    if real:
        store, base, clock = RedisStore(argv[argv.index("--redis") + 1]), 0.2, time.time
        store.r.cmd("FLUSHDB")
    else:
        clock = Clock()
        store, base = MemoryStore(clock), 1.0
    t0 = clock()
    say = lambda m: print(f"t={clock() - t0:5.1f}s  {m}")
    handlers = {"ingest": make_handler(FlakyEmbedder(fail_times=2, down_for={"payroll_tax_faq.md"}))}

    a, _ = jobq.enqueue(store, "ingest", {"file": "leave_policy_v3.2.md"}, "leave_policy_v3.2.md@3.2", now=clock())
    say(f"upload leave_policy v3.2          -> 202, job {a}")
    b, new = jobq.enqueue(store, "ingest", {"file": "leave_policy_v3.2.md"}, "leave_policy_v3.2.md@3.2", now=clock())
    say(f"same upload again (double click)  -> 202, job {b} (new job: {new})")
    c, _ = jobq.enqueue(store, "ingest", {"file": "travel_policy_v3.2.md"}, "travel_policy_v3.2.md@3.2", now=clock())
    say(f"upload travel_policy v3.2         -> 202, job {c}")
    d, _ = jobq.enqueue(store, "ingest", {"file": "lunch_menu.xlsx"}, "lunch_menu.xlsx@1", now=clock())
    say(f"upload lunch_menu.xlsx            -> 202, job {d}")
    e, _ = jobq.enqueue(store, "ingest", {"file": "payroll_tax_faq.md"}, "payroll_tax_faq.md@1", now=clock())
    say(f"upload payroll_tax_faq            -> 202, job {e}  (embedding keeps timing out)")
    say(f"queue: {jobq.counts(store)}")

    for _ in range(30):
        job_id, outcome = jobq.work_once(store, handlers, now=clock(), base=base)
        if job_id:
            say(f"worker: {job_id} {outcome}")
        elif jobq.counts(store)["delayed"]:
            if real:
                time.sleep(base / 2)
            else:
                clock.t += base / 2
        else:
            break
    say(f"queue: {jobq.counts(store)}")
    for j in (a, c, d, e):
        s = jobq.status(store, j)
        extra = (lambda r: f"{r['file']}: {r['chunks']} chunks")(json.loads(s["result"])) if s.get("result") else s.get("error")
        say(f"{j}: {s['status']:<4} x{s['attempts']} {extra}")
    say(f"dead-letter list: {store.lrange(jobq.DEAD)}  (a person looks at these)")


if __name__ == "__main__":
    main(sys.argv[1:])
