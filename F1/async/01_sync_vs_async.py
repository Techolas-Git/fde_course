"""F1.18: 10 Kerala and South-India cities, one by one vs all at once."""
import asyncio
import os
import time
import httpx
import requests
from dotenv import load_dotenv

load_dotenv()
WEATHER_URL = os.getenv("WEATHER_URL", "https://api.open-meteo.com")
CITIES = {
    "Kochi": (9.94, 76.26), "Thiruvananthapuram": (8.49, 76.95), "Kozhikode": (11.25, 75.78),
    "Thrissur": (10.52, 76.22), "Kannur": (11.87, 75.36), "Kottayam": (9.59, 76.52),
    "Palakkad": (10.77, 76.65), "Chennai": (13.09, 80.28), "Bengaluru": (12.97, 77.59), "Mumbai": (19.07, 72.88),
}


def params(lat, lon):
    return {"latitude": lat, "longitude": lon, "current": "temperature_2m"}


def one_by_one():
    temps = {}
    for city, (lat, lon) in CITIES.items():
        r = requests.get(f"{WEATHER_URL}/v1/forecast", params=params(lat, lon), timeout=10)
        temps[city] = r.json()["current"]["temperature_2m"]
    return temps


async def fetch(client, city, lat, lon):
    r = await client.get(f"{WEATHER_URL}/v1/forecast", params=params(lat, lon))
    return city, r.json()["current"]["temperature_2m"]


async def all_at_once():
    async with httpx.AsyncClient(timeout=10) as client:
        pairs = await asyncio.gather(*[fetch(client, c, la, lo) for c, (la, lo) in CITIES.items()])
    return dict(pairs)


if __name__ == "__main__":
    t = time.perf_counter()
    a = one_by_one()
    print(f"One by one:  {time.perf_counter() - t:.2f} s")
    t = time.perf_counter()
    b = asyncio.run(all_at_once())
    print(f"All at once: {time.perf_counter() - t:.2f} s")
    print("Same answers:", a == b)
    for city, temp in b.items():
        print(f"  {city:<19}{temp} °C")
