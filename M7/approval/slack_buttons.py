"""M7.08 · Approval in Slack: a message with Approve / Reject buttons, and the handler for the click.

    python3 approval/slack_buttons.py           # builds the message and handles a signed, simulated click

Real Slack (as in M5.07): post the blocks with chat.postMessage to the job seeker (or a #approvals channel);
set your app's Interactivity Request URL to the handler; check the signature; reply 200 within 3 seconds.
VERIFY in the course Slack workspace (SLACK_BOT_TOKEN, SLACK_SIGNING_SECRET).
Who may click? Only the approver named on the request: anyone else's click is refused and logged.
"""
import hashlib
import hmac
import json
import sys
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from approval.approval_queue import ApprovalQueue      # noqa: E402


def approval_blocks(req):
    p = req["payload"]
    return [
        {"type": "header", "text": {"type": "plain_text", "text": f"Approve this application? ({req['id']})"}},
        {"type": "section", "fields": [{"type": "mrkdwn", "text": f"*Job*\n{p['job']} · {p.get('title', '')}"},
                                       {"type": "mrkdwn", "text": f"*Why*\n{p.get('why', '-')}"}]},
        {"type": "section", "text": {"type": "mrkdwn", "text": f"*Letter*\n>{p.get('letter', '')[:500]}"}},
        {"type": "context", "elements": [{"type": "mrkdwn", "text": "No answer in 48 hours = not sent."}]},
        {"type": "actions", "elements": [
            {"type": "button", "style": "primary", "action_id": "approve", "value": req["id"],
             "text": {"type": "plain_text", "text": "Approve"}},
            {"type": "button", "style": "danger", "action_id": "reject", "value": req["id"],
             "text": {"type": "plain_text", "text": "Reject"}}]}]


def sign(secret, body, ts):
    base = f"v0:{ts}:{body}".encode()
    return "v0=" + hmac.new(secret.encode(), base, hashlib.sha256).hexdigest()


def handle_click(queue, secret, raw_body, ts, signature, allowed_users, now=None):
    """Returns (http_status, message). Checks: signature, age (5 min), who clicked, then decides."""
    now = now or time.time()
    if abs(now - int(ts)) > 300:
        return 401, "too old: possible replay"
    if not hmac.compare_digest(sign(secret, raw_body, ts), signature):
        return 401, "bad signature"
    payload = json.loads(urllib.parse.parse_qs(raw_body)["payload"][0])
    act, user = payload["actions"][0], payload["user"]["id"]
    approval_id = act["value"]
    if user not in allowed_users.get(approval_id, set()):
        return 200, f"{user} may not decide {approval_id}: refused and logged"
    try:
        r = queue.decide(approval_id, act["action_id"], f"slack:{user}")
    except ValueError as e:
        return 200, str(e)
    return 200, f"{approval_id} -> {r['status']} by {user}"


if __name__ == "__main__":
    import tempfile
    secret = "course-signing-secret"
    q = ApprovalQueue(Path(tempfile.mkdtemp()) / "approvals.json")
    req = q.request("apply_job", {"job": "J005", "title": "Junior Forward Deployed Engineer", "resume": "R04",
                                  "why": "4 of 4 skills; Kochi; junior", "letter": "Dear hiring team, ..."}, "applier-agent")
    blocks = approval_blocks(req)
    print("MESSAGE BLOCKS:", " | ".join(b["type"] for b in blocks), "· buttons:",
          [e["action_id"] for e in blocks[-1]["elements"]])
    allowed = {req["id"]: {"U_ARJUN"}}

    def click(user, action, ts=None, tamper=False):
        ts = str(ts or int(time.time()))
        body = "payload=" + urllib.parse.quote(json.dumps({"user": {"id": user}, "actions": [{"action_id": action, "value": req["id"]}]}))
        sig = sign(secret, body, ts)
        if tamper:
            body = body.replace("reject", "approve")
        return handle_click(q, secret, body, ts, sig, allowed)

    print("click by U_RANDOM (approve)        ->", click("U_RANDOM", "approve"))
    print("old click replayed (10 min ago)    ->", click("U_ARJUN", "approve", ts=int(time.time()) - 600))
    print("click changed after signing        ->", click("U_ARJUN", "reject", tamper=True))
    print("click by U_ARJUN (approve)         ->", click("U_ARJUN", "approve"))
    print("double click by U_ARJUN (reject)   ->", click("U_ARJUN", "reject"))
