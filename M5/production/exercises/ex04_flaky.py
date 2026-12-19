"""Exercise 4 (error handling): retries with backoff and a limit on a flaky endpoint.

The mock's /flaky/<key>?fail=N fails the first N calls with 503, then succeeds.
TODO: write my_retry(fn, tries=4, base=0.2) yourself (don't import errors/retry.py):
  - call fn(); on HttpError with status 429/500/502/503/504, or TimeoutError, wait and try again
  - wait base, 2*base, 4*base ... ; honour err.retry_after if the server sent one
  - print each retry like:  "  attempt 1 failed (HTTP 503) -> waiting 0.2s"
  - after `tries` attempts, raise the last error
Run: python3 exercises/ex04_flaky.py   (mocks must be running)
"""
import os
import sys
import time
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common.http import HttpError, call  # noqa: E402,F401


def my_retry(fn, tries=4, base=0.2):
    raise NotImplementedError  # TODO


if __name__ == "__main__":
    for fail in (3, 5):
        key = uuid.uuid4().hex[:6]
        print(f"flaky endpoint that fails {fail} times:")
        t0 = time.time()
        try:
            r = my_retry(lambda: call("GET", f"http://127.0.0.1:8021/flaky/{key}?fail={fail}"))
            print(f"  success on call {r['call']} after {time.time() - t0:.1f}s")
        except HttpError as e:
            print(f"  gave up after 4 tries: HTTP {e.status} -> park the item and alert a human")
