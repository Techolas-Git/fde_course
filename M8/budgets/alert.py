"""Send a budget alert (M8.13). ALERT_WEBHOOK = a Slack (or Teams/Discord-compatible) incoming-webhook URL, kept as a
secret like any key. Without it, the alert is printed, so nothing is silently lost.

Good alerts: say what broke, by how much, since when, and where to look. Few enough that people still read them:
alert on a budget broken over a window (a day of traces), not on one slow request.
"""
import json
import os
import urllib.request


def send(text, url=None):
    url = url or os.environ.get("ALERT_WEBHOOK")
    if not url:
        return f"(no ALERT_WEBHOOK set: alert printed instead) {text}"
    req = urllib.request.Request(url, data=json.dumps({"text": text}).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=5) as r:
        return f"alert sent ({r.status})"
