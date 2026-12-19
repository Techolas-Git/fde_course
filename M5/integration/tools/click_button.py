"""Pretend to be Slack: send a signed button-click payload to your actions server.
Use it to test interactivity without clicking (and to test that bad signatures are rejected).

    python -m tools.click_button --channel C0LEADS --ts 1733212345.000001 --deal 50002 --action mark_contacted
    python -m tools.click_button ... --bad-signature
"""
import argparse, json, os, time, urllib.parse
import httpx
from common.env import load_env, need
load_env()
from webhooks.signing import sign_slack


def click(url, channel, ts, deal, action, user="ammu.counsellor", blocks=None, bad=False, old=False):
    payload = {"type": "block_actions", "user": {"id": "U0AMMU", "name": user}, "channel": {"id": channel},
               "message": {"ts": ts, "text": "New lead", "blocks": blocks or []},
               "actions": [{"action_id": action, "block_id": "lead_actions", "value": str(deal), "type": "button"}],
               "response_url": "https://hooks.slack.com/actions/T0/1/demo"}
    body = urllib.parse.urlencode({"payload": json.dumps(payload)}).encode()
    stamp = int(time.time()) - (600 if old else 0)
    ts_hdr, sig = sign_slack(need("SLACK_SIGNING_SECRET"), body, stamp)
    if bad:
        sig = sig[:-4] + "beef"
    r = httpx.post(url, content=body, headers={"Content-Type": "application/x-www-form-urlencoded",
                                               "X-Slack-Request-Timestamp": ts_hdr, "X-Slack-Signature": sig})
    return r.status_code


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8021/slack/actions")
    ap.add_argument("--channel", default=os.environ.get("SLACK_CHANNEL", "C0LEADS"))
    ap.add_argument("--ts", required=True)
    ap.add_argument("--deal", required=True)
    ap.add_argument("--action", default="mark_contacted", choices=["mark_contacted", "call_now"])
    ap.add_argument("--bad-signature", action="store_true")
    a = ap.parse_args()
    print("HTTP", click(a.url, a.channel, a.ts, a.deal, a.action, bad=a.bad_signature))
