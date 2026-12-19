"""API exercise 4: load an API key from .env.
http://localhost:8000/secure/quote needs the header  X-API-Key: <key>
1. Add a line  QUOTE_API_KEY=demo-key-123  to your .env (NOT to this file)
2. Load it with python-dotenv and send it as a header
3. Print the quote and its author. If the key is missing, print a helpful message instead of crashing."""
import os
import requests
from dotenv import load_dotenv

# TODO
