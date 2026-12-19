"""Two guards every deployed LLM app needs before demo day: a rate limit and a spending cap.

    python3 ship/limits.py        # a short demo

RateLimiter: at most N requests per user (or IP) per window. Stops one person (or a bot) hammering you.
SpendCap:    stop calling the model once today's ₹ spend reaches the cap. Your app says "busy, call us"
             instead of running up a bill. Also set a cap in the provider's console: belt AND braces.
"""
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, max_requests=20, window_seconds=60, clock=time.monotonic):
        self.max, self.window, self.clock = max_requests, window_seconds, clock
        self.hits = defaultdict(deque)

    def allow(self, key):
        now, q = self.clock(), self.hits[key]
        while q and q[0] <= now - self.window:
            q.popleft()
        if len(q) >= self.max:
            return False
        q.append(now)
        return True


class SpendCap:
    def __init__(self, daily_cap_inr=100.0, today=lambda: time.strftime("%Y-%m-%d")):
        self.cap, self.today = daily_cap_inr, today
        self.day, self.spent = today(), 0.0

    def _roll(self):
        if self.today() != self.day:
            self.day, self.spent = self.today(), 0.0

    def can_spend(self):
        self._roll()
        return self.spent < self.cap

    def record(self, inr):
        self._roll()
        self.spent += inr


BUSY = "Sorry, our assistant is busy right now. Please call Malabar Table on +91 98470 00000."


def handle(user_key, message, limiter, cap, call_model):
    if not limiter.allow(user_key):
        return "You're sending messages too fast. Please wait a minute.", 0.0
    if not cap.can_spend():
        return BUSY, 0.0
    reply, cost = call_model(message)
    cap.record(cost)
    return reply, cost


if __name__ == "__main__":
    t = [0.0]
    lim, cap = RateLimiter(3, 60, clock=lambda: t[0]), SpendCap(daily_cap_inr=0.05, today=lambda: "2026-12-14")
    model = lambda m: ("OK: " + m, 0.02)          # pretend each call costs ₹0.02
    for i in range(5):
        print(f"t={t[0]:>3.0f}s anu   ->", handle("anu", f"msg {i}", lim, cap, model)[0]); t[0] += 1
    t[0] = 70
    print(f"t={t[0]:>3.0f}s anu   ->", handle("anu", "msg 5", lim, cap, model)[0])
    print(f"spent today: ₹{cap.spent:.2f} of ₹{cap.cap:.2f}")
