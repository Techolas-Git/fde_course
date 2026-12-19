"""F1.18: async with no internet at all. asyncio.sleep stands in for waiting on the network."""
import asyncio
import time


async def make_tea(name, seconds):
    print(f"{name}: kettle on")
    await asyncio.sleep(seconds)  # others run meanwhile
    print(f"{name}: ready after {seconds} s")
    return name


async def main():
    start = time.perf_counter()
    done = await asyncio.gather(make_tea("Chai", 2),
        make_tea("Sulaimani", 1), make_tea("Coffee", 3))
    took = time.perf_counter() - start
    print(done, f"in {took:.1f} s (not 6 s)")

asyncio.run(main())
