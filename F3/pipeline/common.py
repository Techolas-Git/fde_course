"""Shared pipeline helpers: config from .env, a log file per run, and Telegram alerts."""
import json
import logging
import os
import urllib.request
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def setting(name, default=None):
    value = os.environ.get(name, default)
    if value is None:
        raise RuntimeError(f"Missing setting {name}: add it to .env (see .env.example)")
    return value


def get_logger(name):
    """Log to the screen and to logs/<name>_<YYYY-MM-DD_HHMMSS>.log (one file per run)."""
    (ROOT / "logs").mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    path = ROOT / "logs" / f"{name}_{stamp}.log"
    log = logging.getLogger(name)
    log.setLevel(logging.INFO)
    log.handlers.clear()
    fmt = logging.Formatter("%(asctime)s %(levelname)-7s %(message)s", "%Y-%m-%d %H:%M:%S")
    for h in (logging.FileHandler(path, encoding="utf-8"), logging.StreamHandler()):
        h.setFormatter(fmt)
        log.addHandler(h)
    log.log_path = path
    return log


def send_telegram(text, log=None):
    """Send an alert to the Telegram chat in .env. Never let a failed alert hide the real error."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = os.environ.get("TELEGRAM_CHAT_ID")
    base = os.environ.get("TELEGRAM_API_BASE", "https://api.telegram.org")
    if not token or not chat:
        if log:
            log.warning("No Telegram settings in .env: alert not sent")
        return False
    body = json.dumps({"chat_id": chat, "text": text}).encode()
    req = urllib.request.Request(f"{base}/bot{token}/sendMessage", data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            ok = json.load(r).get("ok", False)
    except Exception as e:  # network down, wrong token…
        if log:
            log.error("Telegram alert failed: %s", e)
        return False
    if log:
        log.info("Telegram alert sent")
    return ok
