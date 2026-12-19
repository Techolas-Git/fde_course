"""What happens on a 429, with and without backoff. Uses the fake model, which
returns '429 Too Many Requests' for its first 3 calls.   python3 apis/backoff_demo.py
"""
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import Message, RateLimited, get_client, with_retries

msgs = [Message("user", "How long does delivery take?")]

print("WRONG: retry instantly in a loop")
llm = get_client("fake", fail_times=3, first_token_delay=0, per_token_delay=0)
t0 = time.perf_counter()
for attempt in range(1, 4):
    try:
        llm.chat(msgs)
        break
    except RateLimited:
        print(f"  try {attempt}: 429 after {time.perf_counter() - t0:.3f} s  <- hammering the API")
print("  3 failed calls in a few milliseconds. Each one still counts against your limit.\n")

print("RIGHT: exponential backoff with jitter (base 0.5 s for the demo; use 1 s in real code)")
llm = get_client("fake", fail_times=3, first_token_delay=0, per_token_delay=0)
t0 = time.perf_counter()
reply = with_retries(lambda: llm.chat(msgs), tries=5, base=0.5, rng=random.Random(14),
                     log=lambda m: print(f"  {m}"))
print(f"  success after {time.perf_counter() - t0:.2f} s: {reply.text}")
