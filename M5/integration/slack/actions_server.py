"""M5.07: handle button clicks (Slack interactivity). Slack POSTs to your Request URL when a button is clicked.

    python -m slack.actions_server         # listens on http://localhost:8021/slack/actions
    (Slack needs a public HTTPS URL: point your tunnel at port 8021 and paste it into
     your app's Interactivity & Shortcuts > Request URL)

Rules: check the signature, reply 200 within 3 seconds, do the slow work after.
"""
import json, os, threading, time, urllib.parse, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from common.env import load_env, need
load_env()
from webhooks.signing import verify_slack
from slack.blocks import after_click
from slack.client import Slack
from crm.hubspot import HubSpot

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
LOG = []


def log(msg):
    line = f"[{datetime.datetime.now(IST):%H:%M:%S}] {msg}"
    LOG.append(line)
    print(line, flush=True)


def handle_click(payload):
    """The slow part, after we have already said 200 to Slack."""
    act = payload["actions"][0]
    deal_id, who = act["value"], payload["user"]["name"]
    channel, ts = payload["channel"]["id"], payload["message"]["ts"]
    hs, sl = HubSpot(verbose=False), Slack()
    stages = hs.deal_stages()
    if act["action_id"] == "mark_contacted":
        deal = hs.get("deals", deal_id, ["dealstage"])
        if deal["properties"]["dealstage"] == stages["Contacted"]:
            log(f"deal {deal_id} already Contacted: nothing to do (double click)")
        else:
            hs.update("deals", deal_id, {"dealstage": stages["Contacted"]})
            log(f"CRM: deal {deal_id} stage -> Contacted ({stages['Contacted']})")
    elif act["action_id"] == "call_now":
        hs.update("deals", deal_id, {"assigned_counsellor": who})
        log(f"CRM: deal {deal_id} assigned_counsellor -> {who}")
    when = datetime.datetime.now(IST).strftime("%I:%M %p")
    blocks = after_click(payload["message"]["blocks"], who, act["action_id"], when)
    sl.update(channel, ts, payload["message"].get("text", "lead"), blocks)
    log(f"Slack: message {ts} edited, buttons replaced by '{blocks[-1]['elements'][0]['text']}'")


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        t0 = time.time()
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        ok, why = verify_slack(need("SLACK_SIGNING_SECRET"), raw, self.headers.get("X-Slack-Request-Timestamp"),
                               self.headers.get("X-Slack-Signature"))
        if not ok:
            log(f"REJECTED click: {why}")
            self.send_response(401); self.end_headers(); return
        payload = json.loads(urllib.parse.parse_qs(raw.decode())["payload"][0])
        self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()  # ack first
        log(f"click '{payload['actions'][0]['action_id']}' by {payload['user']['name']} acked in {1000 * (time.time() - t0):.0f} ms")
        threading.Thread(target=handle_click, args=(payload,), daemon=True).start()


def serve(port=8021):
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    serve()
    print("listening on http://localhost:8021/slack/actions")
    threading.Event().wait()
