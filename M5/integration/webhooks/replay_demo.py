"""M5.08 demo step: the same webhook replayed 3 times.
  Round 1 (naive receiver):      3 contacts, 3 deals, 3 alerts
  Round 2 (idempotent receiver): 1 contact,  1 deal,  1 alert
  Then: a forged request and a stale request are rejected.

    python -m webhooks.replay_demo           (needs the practice server, or your real sandbox + Slack)
"""
import json, os, subprocess, sys, time
import httpx
from common.env import load_env
load_env()
from crm.hubspot import HubSpot
from idem.store import Store
from webhooks import receiver

EVENT = "data/event_anjali.json"


def counts(hs, phone="+919847000012", name="Anjali"):
    contacts = hs.search("contacts", "phone", phone, limit=100)
    deals = [d for d in hs.search("deals", "dealname", f"{name} – Data Analytics", limit=100)]
    base = os.environ.get("SLACK_API_BASE", "")
    alerts = "see #lead-alerts"
    if "localhost" in base:
        msgs = httpx.post(base + "/_messages", headers={"Authorization": "Bearer " + os.environ["SLACK_BOT_TOKEN"]}).json()["messages"]
        alerts = sum(1 for m in msgs if name in m["text"])
    return len(contacts), len(deals), alerts


def replay(*args):
    out = subprocess.run([sys.executable, "-m", "webhooks.replay", EVENT, *args], capture_output=True, text=True)
    print(out.stdout.rstrip())


def reset():
    if "localhost" in os.environ.get("HUBSPOT_BASE", ""):
        httpx.post(os.environ["HUBSPOT_BASE"] + "/_reset")
        subprocess.run([sys.executable, "-m", "crm.setup_properties"], capture_output=True)


if __name__ == "__main__":
    hs = HubSpot(verbose=False)
    st = Store(); st.setup(reset=True)
    reset()
    print("== Round 1: naive receiver, same event x3 ==")
    srv = receiver.serve(port=8030, naive=True, store=st)
    replay("--times", "3"); time.sleep(4)
    print("contacts, deals, alerts =", counts(hs))
    srv.shutdown(); srv.server_close()

    reset(); st.setup(reset=True)
    print("\n== Round 2: idempotent receiver, same event x3 ==")
    receiver.MODE.update(naive=False); receiver.STORE = st
    srv = receiver.serve(port=8031, naive=False, store=st)
    replay("--times", "3", "--url", "http://localhost:8031/webhooks/lead"); time.sleep(3)
    print("contacts, deals, alerts =", counts(hs))
    print("dedupe table:", st.counts())

    print("\n== Round 3: forged and stale requests ==")
    replay("--bad-signature", "--url", "http://localhost:8031/webhooks/lead")
    replay("--old", "--url", "http://localhost:8031/webhooks/lead")
    print("contacts, deals, alerts =", counts(hs))
