"""Run the M5.11 failure drills against the mocks + the Python lead flow, and print a drill record.

Start these first, in two terminals:
    python3 mocks/mock_services.py
    python3 flow/intake_server.py
Then:
    python3 drills/run_drills.py            # all 5 drills (4 required + Slack down)
    python3 drills/run_drills.py --only 4   # just one

For each drill: break one thing, send enquiries, watch what happens, fix it, recover, then COUNT:
lost leads (sent - done) and duplicates (CRM contacts or counsellor alerts above the number of people).
"""
import argparse
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import clients  # noqa: E402
from drills.burst_sender import burst, make_enquiry  # noqa: E402
from replay.replay import send  # noqa: E402

URL = os.environ.get("WEBHOOK_URL", "http://127.0.0.1:8022/webhook/enquiry")
INTAKE = URL.rsplit("/webhook", 1)[0]
SECRET = os.environ.get("WEBHOOK_SECRET", "course-webhook-secret")


def intake(path, post=False):
    req = urllib.request.Request(INTAKE + path, data=b"{}" if post else None, method="POST" if post else "GET")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def wait_idle():
    for _ in range(600):
        if intake("/stats")["queue"] == 0:
            time.sleep(0.6)
            if intake("/stats")["queue"] == 0:
                return
        time.sleep(0.2)


def send_n(prefix, n, text=None):
    for i in range(1, n + 1):
        e = make_enquiry(i, prefix)
        if text:
            e["text"] = text
        send(URL, json.dumps(e, ensure_ascii=False).encode(), SECRET)


def counts():
    s = clients.admin("state")
    ch = {}
    for m in s["slack"]:
        ch[m["channel"]] = ch.get(m["channel"], 0) + 1
    return {"contacts": s["contacts"], "counsellor_slack": ch.get("#counsellors", 0), "error_slack": ch.get("#automation-alerts", 0),
            "emails": len(s["emails"]), "replies": s["replies"], "crm_429": s["crm_429"],
            "error_texts": ["(email) " + e["body"].splitlines()[0] for e in s["emails"] if "Automation alert" in e["subject"]]
            + ["(slack) " + m["text"].splitlines()[0] for m in s["slack"] if m["channel"] == "#automation-alerts"]}


def row(name, broke, sent, after, before_fix=None, held=0):
    lost = sent - after["contacts"]
    dup = max(0, after["contacts"] - sent) + max(0, after["counsellor_slack"] + after["counsellor_email"] - sent)
    return {"drill": name, "broke": broke, "sent": sent, "held_before_fix": held, "contacts": after["contacts"],
            "counsellor_alerts": after["counsellor_slack"] + after["counsellor_email"], "error_alerts": len(after["error_texts"]),
            "lost": lost, "duplicates": dup, "notes": after["error_texts"]}


def drill(n, log):
    clients.admin("reset", {"seed": False})
    st0 = intake("/stats")
    if n == 1:
        clients.admin("set", {"crm_token_expired": True})
        send_n("D1", 5); wait_idle()
        mid = intake("/stats")["flow"]
        log(f"  token expired: replies sent {counts()['replies']}, held {mid.get('held', 0)}, CRM contacts {counts()['contacts']}")
        clients.admin("set", {"crm_token_expired": False})
        r = intake("/rerun-held", post=True)
        log(f"  fixed token -> re-ran held: {r['rerun']} -> {r['results']}")
        name, broke, sent, held = "1 CRM token expired", "CRM returns 401 for every call", 5, mid.get("held", 0)
    elif n == 2:
        clients.admin("set", {"force_429": 6})
        send_n("D2", 3); wait_idle()
        name, broke, sent, held = "2 Rate limit (429)", "next 6 CRM calls get 429 + Retry-After: 1", 3, 0
    elif n == 3:
        clients.admin("set", {"llm": "down"})
        send_n("D3", 4); wait_idle()
        clients.admin("set", {"llm": "ok"})
        e = make_enquiry(5, "D3"); send(URL, json.dumps(e).encode(), SECRET); wait_idle()
        name, broke, sent, held = "3 LLM down", "LLM returns 503 for 4 leads, then comes back", 5, 0
    elif n == 4:
        clients.admin("set", {"crm_rate_per_sec": 5})
        codes, secs = burst(50, URL, SECRET, prefix="D4")
        log(f"  burst: 50 sent in {secs:.2f}s, 202 accepted: {codes.count(202)}")
        t0 = time.time(); wait_idle()
        log(f"  queue drained in {time.time() - t0:.1f}s · CRM 429s answered by retries: {counts()['crm_429']}")
        name, broke, sent, held = "4 Burst of 50", "50 at once; CRM allows 5 calls/s", 50, 0
    else:
        clients.admin("set", {"slack_down": True})
        send_n("D5", 3); wait_idle()
        clients.admin("set", {"slack_down": False})
        e = make_enquiry(4, "D5"); send(URL, json.dumps(e).encode(), SECRET); wait_idle()
        name, broke, sent, held = "5 Slack down (bonus)", "Slack returns 503 for 3 leads, then comes back", 4, 0
    c = counts()
    s = clients.admin("state")
    c["counsellor_email"] = sum(1 for e in s["emails"] if e["subject"].startswith("New lead"))
    st1 = intake("/stats")
    r = row(name, broke, sent, c, held=held)
    r["llm_fallbacks"] = st1["stats"]["llm_fallback"] - st0["stats"]["llm_fallback"]
    r["crm_retries"] = st1["stats"]["crm_retries"] - st0["stats"]["crm_retries"]
    r["via_email"] = c["counsellor_email"]
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", type=int)
    a = ap.parse_args()
    rows = []
    for n in ([a.only] if a.only else [1, 2, 3, 4, 5]):
        print(f"DRILL {n}")
        r = drill(n, print)
        rows.append(r)
        print(f"  result: sent {r['sent']} · contacts {r['contacts']} · counsellor alerts {r['counsellor_alerts']} "
              f"(by email {r['via_email']}) · error alerts {r['error_alerts']} · LLM fallbacks {r['llm_fallbacks']} · "
              f"CRM retries {r['crm_retries']} · LOST {r['lost']} · DUPLICATES {r['duplicates']}")
        for t in r["notes"]:
            print("    alert: " + t)
    print("\nDRILL RECORD")
    print(f"{'drill':24} {'sent':>4} {'held':>4} {'contacts':>8} {'alerts':>6} {'errAl':>5} {'lost':>4} {'dup':>3}")
    for r in rows:
        print(f"{r['drill']:24} {r['sent']:>4} {r['held_before_fix']:>4} {r['contacts']:>8} {r['counsellor_alerts']:>6} "
              f"{r['error_alerts']:>5} {r['lost']:>4} {r['duplicates']:>3}")


if __name__ == "__main__":
    main()
