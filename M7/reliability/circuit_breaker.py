"""M7.11 · A circuit breaker: after N failures in a row, STOP calling the broken service for a while.

    python3 reliability/circuit_breaker.py

  CLOSED     normal: calls go through; count failures in a row
  OPEN       after `fail_max` failures: refuse at once (no waiting on a dead service), use the fallback
  HALF-OPEN  after `reset_after` seconds: let ONE trial call through. Success -> CLOSED. Failure -> OPEN again.
Without it, every user waits for timeouts and retries against a service that is down, and the retries add load.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from reliability.clock import RealClock      # noqa: E402


class CircuitOpen(Exception):
    pass


class CircuitBreaker:
    def __init__(self, name, fail_max=3, reset_after=30.0, clock=None):
        self.name, self.fail_max, self.reset_after = name, fail_max, reset_after
        self.clock = clock or RealClock()
        self.state, self.fails, self.opened_at, self.log = "closed", 0, None, []

    def _to(self, state, why):
        if state != self.state:
            self.log.append((round(self.clock.now(), 1), f"{self.state} -> {state}", why))
            self.state = state

    def call(self, fn, *args, **kwargs):
        if self.state == "open":
            if self.clock.now() - self.opened_at >= self.reset_after:
                self._to("half-open", "trying one call")
            else:
                raise CircuitOpen(f"{self.name} is down (breaker open); not calling it")
        try:
            out = fn(*args, **kwargs)
        except Exception as e:
            self.fails += 1
            if self.state == "half-open" or self.fails >= self.fail_max:
                self.opened_at = self.clock.now()
                self._to("open", f"{self.fails} failure(s) in a row: {e}")
            raise
        self.fails = 0
        self._to("closed", "call succeeded")
        return out


if __name__ == "__main__":
    from reliability.clock import FakeClock
    clock = FakeClock()
    healthy_at = 70                                   # the search service comes back at t = 70 s
    def search():
        if clock.now() < healthy_at:
            raise ConnectionError("search API 503")
        return ["results"]

    br = CircuitBreaker("search", fail_max=3, reset_after=30, clock=clock)
    for t in range(0, 110, 10):
        clock.t = t
        trial = br.state == "open" and t - br.opened_at >= br.reset_after
        try:
            br.call(search)
            r = "ok"
        except CircuitOpen:
            r = "refused at once -> fallback"
        except ConnectionError:
            r = "trial call failed -> open again" if trial else "failed (waited for the error)"
        r = ("trial call " + r) if trial and r == "ok" else r
        print(f"t={t:>3} s  {r:<32} breaker now {br.state}")
    print("\nstate changes:")
    for t, change, why in br.log:
        print(f"  t={t:>5} {change:<20} {why}")
