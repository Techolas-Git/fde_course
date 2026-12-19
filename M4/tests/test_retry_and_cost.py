import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from llm import RateLimited, BadRequest, backoff_delays, with_retries
from llm.pricing import cost_inr, indian_commas


def test_backoff_doubles_and_is_capped():
    d = backoff_delays(tries=7, base=1, cap=8, jitter=0)
    assert d == [1, 2, 4, 8, 8, 8]


def test_retry_waits_then_succeeds():
    waits, calls = [], {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise RateLimited()
        return "ok"
    assert with_retries(flaky, sleep=waits.append, log=lambda *_: None, rng=random.Random(1), jitter=0) == "ok"
    assert waits == [1, 2]


def test_retry_respects_retry_after():
    waits, calls = [], {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] == 1:
            raise RateLimited(retry_after=7)
        return "ok"
    with_retries(flaky, sleep=waits.append, log=lambda *_: None, jitter=0)
    assert waits == [7]


def test_bad_request_is_not_retried():
    calls = {"n": 0}

    def broken():
        calls["n"] += 1
        raise BadRequest("401 invalid x-api-key")
    with pytest.raises(BadRequest):
        with_retries(broken, sleep=lambda s: None, log=lambda *_: None)
    assert calls["n"] == 1


def test_cost_in_rupees():
    # 1,000 in + 200 out on claude-haiku-5-5 at $0.10/$0.50 per M, ₹93 per $
    assert round(cost_inr("claude-haiku-5-5", 1000, 200), 4) == 0.0186


def test_indian_commas():
    assert indian_commas(12345678) == "1,23,45,678"
    assert indian_commas(999) == "999"
