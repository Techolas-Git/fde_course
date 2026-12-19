import os
import requests
from dotenv import load_dotenv

load_dotenv()
TELEGRAM_URL = os.getenv("TELEGRAM_URL", "https://api.telegram.org")


def send_message(chat_id, text):
    r = requests.post(f"{TELEGRAM_URL}/bot{os.getenv('TELEGRAM_BOT_TOKEN')}/sendMessage",
                      json={"chat_id": chat_id, "text": text}, timeout=10)
    data = r.json()
    return data.get("ok", False), data.get("description", "")
