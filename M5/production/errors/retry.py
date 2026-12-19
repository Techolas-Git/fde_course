"""Retries with exponential backoff, a limit, and respect for Retry-After.

Rules (M5.11):
  1. Retry only what can get better by waiting: 429, 500, 502, 503, 504, timeouts, connection errors.
  2. Never retry 400 (bad request), 401/403 (auth) or 404: waiting won't fix them. Fail fast and tell a human.
  3. Wait longer each time: base, 2×base, 4×base ... up to a cap. If the server sends Retry-After, wait that long instead.
  4. Stop after `tries` attempts and raise the last error, so the caller can park the item and alert.
  5. Add jitter (a random part of the wait) in production, so 200 clients don't all retry at the same moment.
"""
import random
import time

from common.http import HttpError

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def backoff(attempt, base=0.5, cap=8.0, jitter=False, rng=random):
    """Seconds to wait before retry number `attempt` (1, 2, 3 ...)."""
    delay = min(cap, base * (2 ** (attempt - 1)))
    if jitter:
        delay = rng.uniform(delay / 2, delay)  # "equal jitter": never less than half the planned wait
    return round(delay, 3)


def is_retryable(err):
    if isinstance(err, HttpError):
        return err.status in RETRYABLE_STATUS
    return isinstance(err, (TimeoutError, ConnectionError))


def with_retry(fn, tries=4, base=0.5, cap=8.0, jitter=False, sleep=time.sleep, on_retry=None):
    """Call fn(); on a retryable error wait and try again, at most `tries` attempts in total."""
    for attempt in range(1, tries + 1):
        try:
            return fn()
        except Exception as err:  # noqa: BLE001 - we re-raise anything we don't handle
            if not is_retryable(err) or attempt == tries:
                raise
            wait = getattr(err, "retry_after", None) or backoff(attempt, base, cap, jitter)
            if on_retry:
                on_retry(attempt, wait, err)
            sleep(wait)
