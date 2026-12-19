from app.ratelimit import RateLimiter


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def test_allows_up_to_the_limit():
    rl = RateLimiter(limit=3, clock=FakeClock())
    assert [rl.allow("1.2.3.4") for _ in range(4)] == [True, True, True, False]


def test_window_resets_after_60_seconds():
    clock = FakeClock()
    rl = RateLimiter(limit=2, clock=clock)
    rl.allow("a"); rl.allow("a")
    assert rl.allow("a") is False
    clock.now = 60.0
    assert rl.allow("a") is True


def test_each_ip_has_its_own_limit():
    rl = RateLimiter(limit=1, clock=FakeClock())
    assert rl.allow("ip-anu") is True
    assert rl.allow("ip-rahul") is True
    assert rl.allow("ip-anu") is False
