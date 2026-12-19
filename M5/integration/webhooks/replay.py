"""The webhook replay tool: send the same signed event N times, like a sender that retries.

    python -m webhooks.replay data/event_anjali.json --times 3         # exact replays
    python -m webhooks.replay data/event_anjali.json --sender          # behave like a real sender: retry on timeout/5xx
    python -m webhooks.replay data/event_anjali.json --bad-signature   # a forged request
    python -m webhooks.replay data/event_anjali.json --old             # a 10-minute-old (replayed) request
"""
import argparse, json, time
import httpx
from common.env import load_env, need
load_env()
from webhooks.signing import sign_lead


def send(url, body, event_id, bad=False, old=False, timeout=3.0):
    ts, sig = sign_lead(need("LEAD_WEBHOOK_SECRET"), body, int(time.time()) - (600 if old else 0))
    if bad:
        sig = sig[:-6] + "c0ffee"
    return httpx.post(url, content=body, timeout=timeout, headers={
        "Content-Type": "application/json", "X-Lead-Timestamp": ts, "X-Lead-Signature": sig, "X-Event-Id": event_id})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("event")
    ap.add_argument("--url", default="http://localhost:8030/webhooks/lead")
    ap.add_argument("--times", type=int, default=1)
    ap.add_argument("--sender", action="store_true", help="retry on timeout or 5xx, with backoff (at-least-once)")
    ap.add_argument("--bad-signature", action="store_true")
    ap.add_argument("--old", action="store_true")
    a = ap.parse_args()
    ev = json.load(open(a.event, encoding="utf-8"))
    body = json.dumps(ev, ensure_ascii=False).encode()
    if a.sender:
        for attempt in range(1, 4):
            t = time.time()
            try:
                r = send(a.url, body, ev["event_id"])
                print(f"attempt {attempt}: HTTP {r.status_code} in {time.time() - t:.1f}s")
                if r.status_code < 500:
                    return
            except httpx.TimeoutException:
                print(f"attempt {attempt}: no reply in 3s -> sender assumes it failed, retries")
            time.sleep(0.5 * attempt)
        return
    for i in range(1, a.times + 1):
        r = send(a.url, body, ev["event_id"], a.bad_signature, a.old)
        print(f"send {i}: HTTP {r.status_code} {r.text}")


if __name__ == "__main__":
    main()
