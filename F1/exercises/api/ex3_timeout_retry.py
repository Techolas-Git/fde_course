"""API exercise 3: add a timeout and retry once.
http://localhost:8000/flaky fails with 503 every other call. Write get_with_retry(url) that:
- always uses timeout=5
- on a timeout or a 5xx status, waits 1 second and tries ONE more time
- returns the JSON on success, or None after the second failure"""
import time
import requests


def get_with_retry(url):
    # TODO
    pass


print(get_with_retry("http://localhost:8000/flaky"))
