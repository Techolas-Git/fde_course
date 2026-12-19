"""F1.18 demo step: five currencies at once with async. Run: python3 fetch_many.py"""
import asyncio
import time
from fx_api import get_rate, get_rates_async

BASES = ["USD", "EUR", "GBP", "SGD", "AUD"]

start = time.perf_counter()
one_by_one = {b: get_rate(b, "INR") for b in BASES}
print(f"One by one: {time.perf_counter() - start:.2f} s")

start = time.perf_counter()
together = asyncio.run(get_rates_async(BASES))
print(f"All at once: {time.perf_counter() - start:.2f} s")

for base, rate in together.items():
    print(f"1 {base} = ₹{rate}")
