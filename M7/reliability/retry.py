"""M7.11 · Retry with backoff, a cap, and jitter. Only for errors that might go away; only for safe-to-repeat calls.

    python3 reliability/retry.py

Retry:      timeouts, 429 too many requests, 5xx server errors, connection resets
Don't:      400 bad input, 401/403 keys and permissions, 404, a refused approval (it won't change by asking again)
Writes:     retry only with an idempotency key (M5.08), so the second try can't apply twice
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class Transient(Exception):
    """Worth retrying."""


class Permanent(Exception):
    """Retrying won't help."""


def retry(fn, attempts=3, base=0.5, cap=4.0, clock=None, rng=random.Random(7), log=None):
    log = log if log is not None else []
    for n in range(1, attempts + 1):
        try:
            out = fn()
            log.append(f"try {n}: ok")
            return out
        except Permanent as e:
            log.append(f"try {n}: {e} -> not retried")
            raise
        except Transient as e:
            if n == attempts:
                log.append(f"try {n}: {e} -> gave up after {attempts} tries")
                raise
            wait = min(cap, base * 2 ** (n - 1)) * (0.5 + rng.random() / 2)      # 'jitter': not all clients at once
            log.append(f"try {n}: {e} -> wait {wait:.2f} s")
            if clock:
                clock.sleep(wait)


if __name__ == "__main__":
    from reliability.clock import FakeClock
    replies = iter([Transient("503 server busy"), Transient("timeout"), "results"])

    def flaky():
        r = next(replies)
        if isinstance(r, Exception):
            raise r
        return r

    for title, fn in (("flaky search", flaky), ("bad key", lambda: (_ for _ in ()).throw(Permanent("401 bad key")))):
        log, clock = [], FakeClock()
        try:
            retry(fn, clock=clock, log=log)
        except Exception:                                  # noqa: BLE001
            pass
        print(f"{title}: " + " | ".join(log) + f"  (waited {clock.now():.2f} s)")
