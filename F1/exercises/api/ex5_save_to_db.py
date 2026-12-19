"""API exercise 5: save API results into PostgreSQL.
Fetch today's max temperature and rain chance for Kochi, Thrissur and Kozhikode (Open-Meteo),
save each into a table `forecasts` (city, day, max_temp, rain_chance), then print the table.
Use parameterised queries (%s) and remember to commit."""
import os
import requests
import psycopg
from dotenv import load_dotenv

load_dotenv()
WEATHER_URL = os.getenv("WEATHER_URL", "https://api.open-meteo.com")
CITIES = {"Kochi": (9.94, 76.26), "Thrissur": (10.52, 76.22), "Kozhikode": (11.25, 75.78)}

CREATE = """CREATE TABLE IF NOT EXISTS forecasts (
    id SERIAL PRIMARY KEY, city TEXT NOT NULL, day DATE NOT NULL,
    max_temp NUMERIC(4,1), rain_chance INTEGER, UNIQUE (city, day))"""

# TODO: connect, create the table, fetch each city, INSERT ... ON CONFLICT (city, day) DO UPDATE ..., commit, print
