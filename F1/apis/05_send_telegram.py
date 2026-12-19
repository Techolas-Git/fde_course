"""F1.17: send yourself a Telegram message with one HTTP POST."""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
TELEGRAM_URL = os.getenv("TELEGRAM_URL", "https://api.telegram.org")
token = os.getenv("TELEGRAM_BOT_TOKEN")
chat_id = os.getenv("TELEGRAM_CHAT_ID")

r = requests.post(f"{TELEGRAM_URL}/bot{token}/sendMessage",
    json={"chat_id": chat_id, "text": "Namaskaram! Your first bot message 🎉"}, timeout=10)
data = r.json()
print("ok:", data["ok"])
if data["ok"]: print("message id:", data["result"]["message_id"])
else:          print("problem:", data["description"])
