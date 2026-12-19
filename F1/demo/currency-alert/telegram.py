"""Send a Telegram message with one HTTP POST (Bot API: https://core.telegram.org/bots/api#sendmessage)."""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
TELEGRAM_URL = os.getenv("TELEGRAM_URL", "https://api.telegram.org")


def send_message(text, chat_id=None, token=None):
    token = token or os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID")
    r = requests.post(f"{TELEGRAM_URL}/bot{token}/sendMessage",
                      json={"chat_id": chat_id, "text": text}, timeout=10)
    data = r.json()
    if not data.get("ok"):
        # never print the token: it is a password for your bot
        raise RuntimeError(f"Telegram said no: {data.get('description')}")
    return data["result"]["message_id"]
