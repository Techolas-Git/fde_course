"""F1.17: find your Telegram chat id. First open your bot in Telegram and press Start."""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
TELEGRAM_URL = os.getenv("TELEGRAM_URL", "https://api.telegram.org")
token = os.getenv("TELEGRAM_BOT_TOKEN")

data = requests.get(f"{TELEGRAM_URL}/bot{token}/getUpdates", timeout=10).json()
if not data["ok"]:
    print("Telegram said:", data["description"], "(check the token in .env)")
for update in data["result"]:
    chat = update["message"]["chat"]
    print(chat["first_name"], "→ chat id", chat["id"])
