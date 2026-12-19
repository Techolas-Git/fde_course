"""M7.11 · Timeouts on every tool call, every model call AND the whole run.

    python3 reliability/timeouts.py

A tool timeout alone is not enough: 8 steps x a 10 s tool timeout = 80 s for one answer. The RUN deadline caps the
total, and each call gets min(its own timeout, time left in the run).
"""
import concurrent.futures as cf
import time


class TimedOut(Exception):
    pass


_POOL = cf.ThreadPoolExecutor(max_workers=8)


def call_with_timeout(fn, seconds, *args, **kwargs):
    """Run fn; give up after `seconds`. (The thread may still finish in the background: tools must be safe to
    abandon, and a write tool needs an idempotency key so a retry can't do it twice.)"""
    fut = _POOL.submit(fn, *args, **kwargs)
    try:
        return fut.result(timeout=seconds)
    except cf.TimeoutError:
        raise TimedOut(f"{getattr(fn, '__name__', 'call')} took longer than {seconds:.1f} s") from None


class RunDeadline:
    def __init__(self, seconds, clock=time.monotonic):
        self.clock, self.end = clock, clock() + seconds

    def left(self):
        return max(0.0, self.end - self.clock())

    def timeout_for(self, own_timeout):
        left = self.left()
        if left <= 0:
            raise TimedOut("the whole run's time is up")
        return min(own_timeout, left)


if __name__ == "__main__":
    def slow_search(q):
        time.sleep(0.6)
        return [q]

    try:
        call_with_timeout(slow_search, 0.2, "solar")
    except TimedOut as e:
        print("tool timeout:", e)
    def read_page():
        time.sleep(0.3)

    run = RunDeadline(1.0)
    for step in range(1, 6):
        try:
            t = run.timeout_for(0.4)
            call_with_timeout(read_page, t)
            print(f"step {step}: ok, {run.left():.1f} s left in the run")
        except TimedOut as e:
            print(f"step {step}: stopped - {e}")
            break
