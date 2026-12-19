"""Exercise C1: this prompt never caches. Find out why, reorder it, and measure before and after.

    python3 prompt_ops/caching/exercise_c1_reorder.py

TODO: change build_prompt() so the part that is the same for every chat comes first and the
changing parts come last. Keep the cache breakpoint right after the stable part.
Then run again and fill in the table in your notes: tokens written, tokens read, ₹ for 5 chats.
"""
import os, sys
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from llm.caching import CacheSimulator, cost_inr_cached
from nila_kart_prompt import stable_prompt

CHATS = [("Anu", "Is the honey raw?"), ("Faisal", "Do you ship to Dubai?"), ("Meera", "Halwa ethra naal irikkum?"),
         ("George", "Can I pay half by UPI?"), ("Liya", "Is delivery free?")]


def build_prompt(name, now, message):
    """Returns (blocks, cut): the prompt as blocks, and where the cache breakpoint goes."""
    header = f"Current time: {now:%Y-%m-%d %H:%M:%S}. Customer name: {name}.\n"     # <- changes every chat
    return [header, stable_prompt(), f"Customer: {message}\n"], 2


if __name__ == "__main__":
    sim, total = CacheSimulator("claude-haiku-5-5", clock=iter(range(0, 1000, 20)).__next__), 0.0
    now = datetime(2026, 12, 14, 19, 0)
    for i, (name, msg) in enumerate(CHATS):
        blocks, cut = build_prompt(name, now + timedelta(seconds=20 * i), msg)
        u = sim.call(blocks, cut, output_tokens=60)
        total += cost_inr_cached("claude-haiku-5-5", u)
        print(f"{name:7} written={u.cache_write:<5} read={u.cache_read:<5}")
    print(f"5 chats: ₹{total:.5f}")
