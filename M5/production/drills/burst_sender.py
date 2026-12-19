"""Burst sender: fire N signed enquiries at the webhook at the same moment (an Instagram ad going viral).

    python3 drills/burst_sender.py                       # 50 enquiries to the local intake
    python3 drills/burst_sender.py --n 200 --url https://n8n.example.in/webhook/enquiry

Every enquiry has a different, course-made phone number, so after the burst you expect
exactly N CRM contacts and N counsellor alerts: no fewer (lost) and no more (duplicates).
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from replay.replay import send  # noqa: E402

NAMES = ["Anjali Nair", "Arjun Menon", "Fathima Rahman", "Rahul K", "Sneha Varghese", "Muhammed Haneef", "Aswathy P",
         "Vishnu Pillai", "Nimisha Jose", "Sreejith Babu"]
TEXTS = ["Data analytics course fees ethra aanu?", "I want to join the full stack web course", "ടാലി കോഴ്സ് ഉണ്ടോ?",
         "Digital marketing weekend batch undo?", "Python basics for beginners, fees please"]


def make_enquiry(i, prefix="B", received_at="2026-12-03T11:00:00+05:30"):
    return {"id": f"{prefix}-{i:04d}", "channel": "form", "name": NAMES[i % len(NAMES)],
            "phone": f"+9194{sum(map(ord, prefix)) % 90 + 10:02d}{i:06d}", "email": f"lead{i}@example.in", "text": TEXTS[i % len(TEXTS)],
            "received_at": received_at}


def _safe_send(url, raw, secret):
    try:
        return send(url, raw, secret)[0]
    except OSError as err:  # connection refused / reset: the front door dropped this lead
        return f"failed: {err.__class__.__name__}"


def burst(n, url, secret, prefix="B"):
    raws = [json.dumps(make_enquiry(i, prefix), ensure_ascii=False).encode() for i in range(1, n + 1)]
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=n) as ex:
        codes = list(ex.map(lambda r: _safe_send(url, r, secret), raws))
    return codes, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--url", default=os.environ.get("WEBHOOK_URL", "http://127.0.0.1:8022/webhook/enquiry"))
    a = ap.parse_args()
    codes, secs = burst(a.n, a.url, os.environ.get("WEBHOOK_SECRET", "course-webhook-secret"))
    print(f"sent {a.n} enquiries in {secs:.2f}s · accepted (202): {codes.count(202)} · other: {a.n - codes.count(202)}")


if __name__ == "__main__":
    main()
