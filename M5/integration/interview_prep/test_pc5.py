import pytest
from interview_prep.pc5 import fetch_all, Retryable, retry, retry_after_seconds, upsert, dedupe_events, chunks, RateLimiter, merge_leads

PAGES = {None: {"results": [1, 2], "next": "a"}, "a": {"results": [3, 4], "next": "b"}, "b": {"results": [5], "next": None}}


def test_p1_fetch_all():
    assert fetch_all(lambda after: PAGES[after]) == [1, 2, 3, 4, 5]
    assert fetch_all(lambda after: {"results": [], "next": None}) == []


def test_p1_repeated_cursor():
    with pytest.raises(RuntimeError):
        fetch_all(lambda after: {"results": [0], "next": "x"})


def test_p2_retry_succeeds_and_waits():
    waits, calls = [], {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 4:
            raise Retryable()
        return "ok"
    assert retry(flaky, sleep=waits.append) == "ok"
    assert waits == [0.5, 1.0, 2.0]


def test_p2_retry_cap_and_give_up():
    waits = []

    def always():
        raise Retryable()
    with pytest.raises(Retryable):
        retry(always, retries=6, sleep=waits.append)
    assert waits == [0.5, 1.0, 2.0, 4.0, 8.0, 8.0]


def test_p2_other_errors_not_retried():
    waits = []
    with pytest.raises(ValueError):
        retry(lambda: (_ for _ in ()).throw(ValueError()), sleep=waits.append)
    assert waits == []


def test_p3_retry_after():
    assert retry_after_seconds("7") == 7.0
    assert retry_after_seconds(None) == 1.0
    assert retry_after_seconds("Wed, 09 Dec 2026 03:30:10 GMT", now=1796787000) == 10.0
    assert retry_after_seconds("soon") == 1.0


def test_p4_upsert_idempotent():
    t = {}
    assert upsert(t, "+919847000012", {"name": "Anjali"}) == (1, True)
    assert upsert(t, "+919847000012", {"score": "hot"}) == (1, False)
    assert upsert(t, "+919000000034", {"name": "Fathima"}) == (2, True)
    assert t["+919847000012"] == {"id": 1, "name": "Anjali", "score": "hot"}


def test_p5_dedupe():
    ev = [{"event_id": "a", "n": 1}, {"event_id": "b", "n": 2}, {"event_id": "a", "n": 3}]
    assert [e["n"] for e in dedupe_events(ev)] == [1, 2]


def test_p6_chunks():
    assert [len(c) for c in chunks(list(range(250)))] == [100, 100, 50]
    assert chunks([], 100) == []
    with pytest.raises(ValueError):
        chunks([1], 0)


def test_p7_rate_limiter():
    rl = RateLimiter(3, 10)
    assert [rl.allow(t) for t in (0, 1, 2, 3)] == [True, True, True, False]
    assert rl.wait_time(3) == 7
    assert rl.allow(10) is True


def test_p8_merge():
    form = {"name": "Anjali Menon", "email": "a@example.in", "score": "warm", "at": 1}
    tg = {"name": "Anjali", "email": "", "score": "hot", "at": 2}
    assert merge_leads(form, tg) == {"name": "Anjali", "email": "a@example.in", "score": "hot", "at": 2}
    assert merge_leads(tg, form) == merge_leads(form, tg)
