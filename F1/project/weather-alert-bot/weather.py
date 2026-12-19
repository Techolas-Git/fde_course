"""Reuse your weather lookup tool code here: you need today's rain chance and max temperature for a city."""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
GEO_URL = os.getenv("GEO_URL", "https://geocoding-api.open-meteo.com")
WEATHER_URL = os.getenv("WEATHER_URL", "https://api.open-meteo.com")


def today_forecast(city):
    """(day, rain_chance, max_temp) for today, or None if the city isn't found."""
    # TODO
