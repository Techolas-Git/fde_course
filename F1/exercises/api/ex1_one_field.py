"""API exercise 1: call a public API and print one field.
Call the Frankfurter API for 1 GBP in INR and print only the rate, like:  1 GBP = 118.72 INR"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
FX_URL = os.getenv("FX_URL", "https://api.frankfurter.dev")

# TODO: requests.get(...) with params base=GBP and symbols=INR, and a timeout
# TODO: print the rate in the format above
