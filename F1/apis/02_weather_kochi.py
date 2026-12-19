"""F1.17 lab: today's forecast for Kochi from Open-Meteo (free, no key).
Step 1 turns a city name into coordinates (geocoding). Step 2 asks for the forecast."""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
GEO_URL = os.getenv("GEO_URL", "https://geocoding-api.open-meteo.com")
WEATHER_URL = os.getenv("WEATHER_URL", "https://api.open-meteo.com")

# Step 1: city name -> latitude and longitude. countryCode=IN matters: without it you get Kochi, Japan!
geo = requests.get(f"{GEO_URL}/v1/search",
                   params={"name": "Kochi", "count": 1, "countryCode": "IN"}, timeout=10).json()
place = geo["results"][0]
print(f"Found {place['name']}, {place['admin1']}: {place['latitude']}, {place['longitude']}")

# Step 2: coordinates -> forecast
params = {
    "latitude": place["latitude"],
    "longitude": place["longitude"],
    "current": "temperature_2m,relative_humidity_2m",
    "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
    "timezone": "Asia/Kolkata",
    "forecast_days": 1,
}
r = requests.get(f"{WEATHER_URL}/v1/forecast", params=params, timeout=10)
r.raise_for_status()      # stop here with an error if the status code is 4xx or 5xx
w = r.json()
print(f"Now: {w['current']['temperature_2m']} °C, humidity {w['current']['relative_humidity_2m']}%")
print(f"Today: {w['daily']['temperature_2m_min'][0]}–{w['daily']['temperature_2m_max'][0]} °C, "
      f"rain chance {w['daily']['precipitation_probability_max'][0]}%")
