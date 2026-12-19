"""A simple per-IP rate limit: at most `limit` requests in any 60-second window.
Good enough for a student project on one server. Big apps use Redis or the host's built-in limits."""
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, limit: int, window_seconds: float = 60.0, clock=time.monotonic) -> None:
        self.limit = limit
        self.window = window_seconds
        self.clock = clock
        self.hits: dict[str, deque] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = self.clock()
        q = self.hits[key]
        while q and now - q[0] >= self.window:
            q.popleft()  # forget hits older than the window
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True
