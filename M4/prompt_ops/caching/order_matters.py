"""Why order matters: the same 5 chats, prompt built two ways, through the cache simulator.

    python3 prompt_ops/caching/order_matters.py

BAD:  the customer's message first, then the long policy  -> the prefix is different every time
GOOD: the long policy first, then the customer's message  -> the prefix is identical every time
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from llm.caching import CacheSimulator, CacheUsage, cost_inr_cached
from nila_kart_prompt import stable_prompt

MODEL = "claude-haiku-5-5"
CHATS = ["Where is my order NK-48213?", "Do you ship to Dubai?", "Is the honey raw?",
         "Ente saree return cheyyan pattumo?", "How much is the spice gift box?"]


class Clock:            # a pretend clock: one chat every 20 seconds
    t = 0.0
    def __call__(self):
        Clock.t += 20
        return Clock.t


def run(order):
    sim = CacheSimulator(MODEL, clock=Clock())
    total = 0.0
    print(f"\n{order} ORDER  ({MODEL})")
    print(f"{'chat':<5}{'uncached':>9}{'written':>9}{'read':>7}{'cost':>10}")
    for i, msg in enumerate(CHATS, 1):
        user = f"\nCustomer message: {msg}\n"
        if order == "BAD":
            blocks, cut = [user, stable_prompt()], 2        # breakpoint after the policy, but the message is in front
        else:
            blocks, cut = [stable_prompt(), user], 1        # breakpoint after the policy
        u = sim.call(blocks, cut, output_tokens=60)
        c = cost_inr_cached(MODEL, u)
        total += c
        print(f"{i:<5}{u.uncached:>9}{u.cache_write:>9}{u.cache_read:>7}{'₹%.5f' % c:>10}")
    print(f"{'total':<30}{'₹%.5f' % total:>10}")
    return total


if __name__ == "__main__":
    nocache = sum(cost_inr_cached(MODEL, CacheUsage(1602 + 12, 0, 0, 60)) for _ in CHATS)
    bad, good = run("BAD"), run("GOOD")
    print(f"\nNo caching at all: ₹{nocache:.5f}")
    print(f"BAD order costs {bad / nocache:.2f}x no-caching (it pays to WRITE every time and never reads).")
    print(f"GOOD order costs {good / nocache:.2f}x no-caching.")
