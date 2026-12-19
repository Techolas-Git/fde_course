"""Rate limits and a daily rupee cap, shown with a fake clock (M8.05).    python3 ratelimit/demo.py [--redis URL]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ratelimit.spend import DailySpend  # noqa: E402
from ratelimit.token_bucket import MemoryBucket, RedisBucket  # noqa: E402


class Clock:
    t = 0.0

    def __call__(self):
        return self.t


def run(bucket, clock, label):
    print(f"--- {label}: burst 5, refill 20 per minute (1 every 3 s) ---")
    line = []
    for i in range(8):                        # 8 questions in the same second
        ok, wait = bucket.take("anu")
        line.append("ok" if ok else f"429({wait}s)")
    print("t=0s  8 requests:", " ".join(line))
    clock.t += 6
    print("t=6s  2 requests:", " ".join("ok" if bucket.take("anu")[0] else "429" for _ in range(2)))
    print("t=6s  rahul     :", "ok" if bucket.take("rahul")[0] else "429", "(each user has their own bucket)")


if __name__ == "__main__":
    c = Clock()
    run(MemoryBucket(5, 20, clock=c), c, "in memory (one replica)")
    if "--redis" in sys.argv:
        from ratelimit.resp import MiniRedis
        r = MiniRedis(sys.argv[sys.argv.index("--redis") + 1])
        r.cmd("DEL", "rl:anu", "rl:rahul")
        c2 = Clock()
        c2.t = 1_000_000.0
        b1, b2 = RedisBucket(r, 5, 20, clock=c2), RedisBucket(r, 5, 20, clock=c2)
        print("--- in Redis, shared by two replicas ---")
        res = [("A" if i % 2 == 0 else "B") + (":ok" if (b1 if i % 2 == 0 else b2).take("anu")[0] else ":429") for i in range(8)]
        print("8 requests alternating replica A and B:", " ".join(res), "→ 5 allowed IN TOTAL, not 5 each")
    print("--- daily rupee cap: Rs 0.05 per user per day ---")
    sp = DailySpend(0.05, today=lambda: "2026-12-17")
    for i in range(1, 8):
        if not sp.allowed("anu", 0.008):
            print(f"question {i}: refused (Rs {sp.spent[('anu', '2026-12-17')]:.3f} spent today)")
            break
        sp.record("anu", 0.008)
    print("next day:", "allowed" if DailySpend(0.05, today=lambda: "2026-12-18").allowed("anu", 0.008) else "refused")
