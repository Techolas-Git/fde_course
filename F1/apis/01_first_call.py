"""F1.17: your first API call. How many rupees is 1 US dollar today?"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
FX_URL = os.getenv("FX_URL", "https://api.frankfurter.dev")

r = requests.get(f"{FX_URL}/v1/latest", params={"base": "USD", "symbols": "INR"}, timeout=10)
print("URL sent:   ", r.url)
print("Status code:", r.status_code)
data = r.json()            # turn the JSON text into a Python dict
print("Whole reply:", data)
print("1 USD =", data["rates"]["INR"], "INR on", data["date"])
