"""Retries with exponential backoff and jitter.

Wait 1 s, then 2 s, then 4 s, ... (doubling each time, up to a cap), plus a small
random extra ("jitter") so 30 learners don't all retry at the same instant.
Never retry instantly in a loop: that makes a 429 worse.
"""
import random
import time

from .errors import RETRYABLE, RateLimited


def backoff_delays(tries=5, base=1.0, cap=20.0, jitter=0.25, rng=None):
    """The waits we would use between tries. tries=5 -> 4 waits."""
    rng = rng or random.Random()
    out = []
    for attempt in range(tries - 1):
        wait = min(cap, base * (2 ** attempt))
        out.append(round(wait + rng.uniform(0, jitter * wait), 2))
    return out


def with_retries(fn, tries=5, base=1.0, cap=20.0, jitter=0.25, sleep=time.sleep, log=print, rng=None):
    """Call fn(); on a retryable error wait and try again. Re-raise after the last try."""
    delays = backoff_delays(tries, base, cap, jitter, rng)
    for attempt in range(1, tries + 1):
        try:
            return fn()
        except RETRYABLE as e:
            if attempt == tries:
                log(f"try {attempt}: {type(e).__name__} -> giving up")
                raise
            wait = delays[attempt - 1]
            if isinstance(e, RateLimited) and e.retry_after:
                wait = max(wait, e.retry_after)   # the server knows best
            log(f"try {attempt}: {type(e).__name__} -> waiting {wait:.2f} s")
            sleep(wait)
