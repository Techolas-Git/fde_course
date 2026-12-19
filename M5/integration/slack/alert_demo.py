"""M5.07 demo step, end to end: lead -> CRM deal -> Slack alert with buttons -> click -> CRM stage + message edited.
The click is simulated with tools/click_button.py (a signed request, exactly what Slack sends).

    python -m slack.alert_demo
"""
import os, time
from common.env import load_env
load_env()
from crm.hubspot import HubSpot
from crm.crm_writer import upsert_lead
from slack.blocks import lead_alert, crm_link
from slack.client import Slack
from slack import actions_server
from tools.click_button import click

if __name__ == "__main__":
    hs, sl = HubSpot(verbose=False), Slack()
    stages = hs.deal_stages()
    names = {v: k for k, v in stages.items()}
    lead = {"firstname": "Fathima", "lastname": "Nasrin", "phone_e164": "+919000000034", "course": "Digital Marketing",
            "lead_score": "hot", "language": "ml", "source": "telegram", "consent": True,
            "reason": "Wants the January batch; asked about fees and EMI twice."}
    r = upsert_lead(hs, lead, stages["New enquiry"])
    print(f"1 CRM: deal {r['deal_id']} in stage '{names[r['deal_stage']]}'")
    text, blocks = lead_alert(lead, r["deal_id"], crm_link("12345678", r["deal_id"]))
    msg = sl.post(os.environ.get("SLACK_CHANNEL", "C0LEADS"), text, blocks)
    print(f"2 Slack: alert posted, ts {msg['ts']}, buttons: Call now | Mark contacted")
    actions_server.serve()
    code = click("http://localhost:8021/slack/actions", msg["channel"], msg["ts"], r["deal_id"], "mark_contacted", blocks=blocks)
    print(f"3 click 'Mark contacted' -> HTTP {code}")
    time.sleep(1.0)
    d = hs.get("deals", r["deal_id"], ["dealstage"])
    print(f"4 CRM now: deal {r['deal_id']} in stage '{names[d['properties']['dealstage']]}'")
    code = click("http://localhost:8021/slack/actions", msg["channel"], msg["ts"], r["deal_id"], "mark_contacted", blocks=blocks)
    time.sleep(1.0)
    print(f"5 same click again (double click) -> HTTP {code}")
    print(f"6 forged click -> HTTP {click('http://localhost:8021/slack/actions', msg['channel'], msg['ts'], r['deal_id'], 'mark_contacted', bad=True)}")
    print(f"7 10-minute-old click -> HTTP {click('http://localhost:8021/slack/actions', msg['channel'], msg['ts'], r['deal_id'], 'mark_contacted', old=True)}")
