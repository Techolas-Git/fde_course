import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ship"))
from limits import BUSY, RateLimiter, SpendCap, handle


def test_rate_limit_per_user_and_window():
    t = [0.0]
    lim = RateLimiter(2, 60, clock=lambda: t[0])
    assert lim.allow("a") and lim.allow("a") and not lim.allow("a")
    assert lim.allow("b")                       # other users unaffected
    t[0] = 61
    assert lim.allow("a")                       # window moved on


def test_spend_cap_stops_calls_and_resets_next_day():
    day = ["2026-12-14"]
    cap = SpendCap(0.05, today=lambda: day[0])
    lim = RateLimiter(100, 60)
    calls = []
    model = lambda m: (calls.append(m) or "ok", 0.03)
    assert handle("u", "1", lim, cap, model)[0] == "ok"
    assert handle("u", "2", lim, cap, model)[0] == "ok"
    assert handle("u", "3", lim, cap, model)[0] == BUSY and len(calls) == 2
    day[0] = "2026-12-15"
    assert handle("u", "4", lim, cap, model)[0] == "ok"
