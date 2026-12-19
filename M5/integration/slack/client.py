"""Minimal Slack Web API client with httpx: post, update, and respect rate limits (429 + Retry-After)."""
import os, time
import httpx


class SlackError(Exception):
    pass


class Slack:
    def __init__(self, token=None, base=None):
        self.token = token or os.environ.get("SLACK_BOT_TOKEN")
        if not self.token:
            raise SystemExit("Missing SLACK_BOT_TOKEN. Run the OAuth install first (python -m oauth.slack_install).")
        self.base = (base or os.environ.get("SLACK_API_BASE", "https://slack.com/api")).rstrip("/")
        self.c = httpx.Client(timeout=10.0, headers={"Authorization": f"Bearer {self.token}",
                                                     "Content-Type": "application/json; charset=utf-8"})

    def call(self, method, payload, tries=4):
        for attempt in range(tries):
            r = self.c.post(f"{self.base}/{method}", json=payload)
            if r.status_code == 429:
                wait = float(r.headers.get("Retry-After", 1))
                print(f"    slack 429 on {method} -> wait {wait:g}s")
                time.sleep(wait)
                continue
            data = r.json()
            if not data.get("ok"):  # Slack says HTTP 200 even for errors: always check "ok"
                raise SlackError(f"{method}: {data.get('error')}" + (f" (needed {data['needed']})" if data.get("needed") else ""))
            return data
        raise SlackError(f"{method}: still rate-limited after {tries} tries")

    def post(self, channel, text, blocks=None, thread_ts=None):
        body = {"channel": channel, "text": text, "blocks": blocks or []}
        if thread_ts:
            body["thread_ts"] = thread_ts  # reply in the thread under the original alert
        return self.call("chat.postMessage", body)

    def update(self, channel, ts, text, blocks=None):
        return self.call("chat.update", {"channel": channel, "ts": ts, "text": text, "blocks": blocks or []})
