"""A clock you can move by hand, so timeouts, backoff and circuit breakers can be shown without waiting."""
import time


class RealClock:
    def now(self):
        return time.monotonic()

    def sleep(self, s):
        time.sleep(s)


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += s

    def advance(self, s):
        self.t += s
