"""Webhook replay tool (from M5.08): sign an event with HMAC and send it, once or several times.

    python3 replay/replay.py event.json                 # send once
    python3 replay/replay.py event.json --times 3       # the same event 3 times (idempotency test)
    python3 replay/replay.py event.json --bad-signature # should be rejected with 401
    python3 replay/replay.py event.json --url https://n8n.example.in/webhook/enquiry   # production URL
"""
import argparse
import hashlib
import hmac
import json
import os
import urllib.error
import urllib.request


def send(url, raw, secret, bad=False):
    sig = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    if bad:
        sig = "sha256=" + "0" * 64
    req = urllib.request.Request(url, data=raw, method="POST", headers={"Content-Type": "application/json", "X-Signature": sig})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("event")
    ap.add_argument("--url", default=os.environ.get("WEBHOOK_URL", "http://127.0.0.1:8022/webhook/enquiry"))
    ap.add_argument("--times", type=int, default=1)
    ap.add_argument("--bad-signature", action="store_true")
    a = ap.parse_args()
    raw = json.dumps(json.load(open(a.event)), ensure_ascii=False).encode()
    secret = os.environ.get("WEBHOOK_SECRET", "course-webhook-secret")
    for i in range(1, a.times + 1):
        code, body = send(a.url, raw, secret, a.bad_signature)
        print(f"send {i}: HTTP {code} {body}")


if __name__ == "__main__":
    main()
