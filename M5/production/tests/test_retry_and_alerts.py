import pytest

from common.http import HttpError
from common.phone import normalise_phone
from errors.alerter import Alerter
from errors.retry import backoff, with_retry


def flaky(fails, err):
    calls = {"n": 0}

    def fn():
        calls["n"] += 1
        if calls["n"] <= fails:
            raise err
        return "ok"
    return fn, calls


def test_backoff_doubles_and_caps():
    assert [backoff(a, base=0.5, cap=4) for a in range(1, 6)] == [0.5, 1.0, 2.0, 4.0, 4.0]


def test_retries_then_succeeds():
    waits = []
    fn, calls = flaky(2, HttpError(503, {}))
    assert with_retry(fn, tries=4, base=0.1, sleep=waits.append) == "ok"
    assert calls["n"] == 3 and waits == [0.1, 0.2]


def test_gives_up_after_limit():
    fn, calls = flaky(9, HttpError(503, {}))
    with pytest.raises(HttpError):
        with_retry(fn, tries=4, base=0.1, sleep=lambda s: None)
    assert calls["n"] == 4


def test_never_retries_auth_errors():
    fn, calls = flaky(9, HttpError(401, {"category": "EXPIRED_AUTHENTICATION"}))
    with pytest.raises(HttpError):
        with_retry(fn, tries=4, sleep=lambda s: None)
    assert calls["n"] == 1


def test_honours_retry_after():
    waits = []
    fn, _ = flaky(1, HttpError(429, {}, retry_after=7))
    with_retry(fn, tries=3, base=0.1, sleep=waits.append)
    assert waits == [7]


def test_one_alert_per_incident():
    sent, t = [], [0]
    a = Alerter(sent.append, remind_after=1800, clock=lambda: t[0])
    for _ in range(200):
        a.failure("lead-flow", "CRM 503", "x", "y")
    assert len(sent) == 1
    t[0] = 1900
    a.failure("lead-flow", "CRM 503", "x", "y")       # one reminder after 30 minutes
    a.resolve("lead-flow", "CRM 503")
    assert len(sent) == 3 and "201 failures" in sent[-1]


@pytest.mark.parametrize("raw,want", [("98470 12345", "+919847012345"), ("+91-98470-12345", "+919847012345"),
                                      ("09847012345", "+919847012345"), ("919847012345", "+919847012345"), ("12345", None)])
def test_phone(raw, want):
    assert normalise_phone(raw) == want
