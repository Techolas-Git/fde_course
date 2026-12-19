"""Talk to Open-Meteo: find a city, then get its weather. No API key needed.
Docs: https://open-meteo.com/en/docs and https://open-meteo.com/en/docs/geocoding-api"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
GEO_URL = os.getenv("GEO_URL", "https://geocoding-api.open-meteo.com")
WEATHER_URL = os.getenv("WEATHER_URL", "https://api.open-meteo.com")

CODES = {0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast", 45: "Fog",
         51: "Light drizzle", 61: "Light rain", 63: "Moderate rain", 65: "Heavy rain",
         80: "Rain showers", 95: "Thunderstorm"}


class WeatherError(Exception):
    """Something went wrong talking to the weather service."""


def describe(code):
    """'Moderate rain' for 63; something sensible for a code that isn't in CODES."""
    # TODO


def find_city(name):
    """Return {'name', 'region', 'lat', 'lon'} for the best match in India, or None if not found.
    Hints: /v1/search with name, count=1, countryCode=IN. A misspelled city gives a reply with no "results" key.
    Turn timeouts and connection errors into WeatherError with a friendly message."""
    # TODO


def get_weather(lat, lon):
    """The JSON for the current weather and a 3-day daily forecast (timezone Asia/Kolkata)."""
    # TODO


def format_report(place, w):
    """A few readable lines: the city, now, and one line per day."""
    # TODO
