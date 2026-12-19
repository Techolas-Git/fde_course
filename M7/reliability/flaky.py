"""A search service you can break on purpose: ok | down | slow | flaky (fails every other call)."""
import time

from agentkit import search as S


class FlakySearch:
    def __init__(self, mode="ok", slow_s=0.5):
        self.mode, self.slow_s, self.calls = mode, slow_s, 0

    def __call__(self, query):
        self.calls += 1
        if self.mode == "down":
            raise ConnectionError("search API 503 Service Unavailable")
        if self.mode == "slow":
            time.sleep(self.slow_s)
        if self.mode == "flaky" and self.calls % 2 == 1:
            raise TimeoutError("search API timed out")
        return S.search(query, 5)
