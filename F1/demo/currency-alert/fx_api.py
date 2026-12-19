"""Fetch exchange rates from the Frankfurter API (free, no key: https://frankfurter.dev)."""
import os
import asyncio
import requests
import httpx
from dotenv import load_dotenv

load_dotenv()
FX_URL = os.getenv("FX_URL", "https://api.frankfurter.dev")


def get_rate(base="USD", target="INR"):
    """How many `target` for 1 `base`. Raises RuntimeError with a clear message if anything goes wrong."""
    try:
        r = requests.get(f"{FX_URL}/v1/latest", params={"base": base, "symbols": target}, timeout=10)
    except requests.exceptions.Timeout:
        raise RuntimeError("The rates API took too long to answer")
    except requests.exceptions.ConnectionError:
        raise RuntimeError("Could not reach the rates API. Check the internet connection")
    if r.status_code != 200:
        raise RuntimeError(f"Rates API answered {r.status_code}: {r.text[:80]}")
    return r.json()["rates"][target]


async def _one(client, base, target):
    r = await client.get(f"{FX_URL}/v1/latest", params={"base": base, "symbols": target})
    r.raise_for_status()
    return base, r.json()["rates"][target]


async def get_rates_async(bases, target="INR"):
    """Fetch several base currencies at the same time. Returns {base: rate}."""
    async with httpx.AsyncClient(timeout=10) as client:
        results = await asyncio.gather(*[_one(client, b, target) for b in bases])
    return dict(results)
