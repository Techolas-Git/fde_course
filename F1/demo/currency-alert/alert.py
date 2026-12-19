"""Currency exchange-rate alert, finished version (F1.19).
Every run: fetch USD→INR, save it to PostgreSQL, and send a Telegram alert if the rate
has just crossed ALERT_THRESHOLD. Run by cron every morning at 7."""
import os
import sys
from datetime import datetime
from decimal import Decimal
from dotenv import load_dotenv

from db import get_conn
from fx_api import get_rate
from rate_history import RateHistory
from telegram import send_message

load_dotenv()
THRESHOLD = Decimal(os.getenv("ALERT_THRESHOLD", "89.00"))


def crossed(previous, now, threshold):
    """True only on the run where the rate goes from at-or-below the threshold to above it."""
    if previous is None:
        return now > threshold
    return previous <= threshold < now


def log(msg):
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}", flush=True)


def main():
    try:
        rate = Decimal(str(get_rate("USD", "INR")))
    except RuntimeError as e:
        log(f"ERROR {e}")
        return 1
    with get_conn() as conn:
        history = RateHistory(conn, "INR")
        previous = history.latest()
        history.add(rate)
        log(f"USD→INR {rate} (previous {previous}, threshold {THRESHOLD})")
        if crossed(previous, rate, THRESHOLD):
            send_message(f"₹ alert: 1 USD = ₹{rate}, above your limit of ₹{THRESHOLD}.")
            log("Telegram alert sent")
        else:
            log("No alert")
    return 0


if __name__ == "__main__":
    sys.exit(main())
