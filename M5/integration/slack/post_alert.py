"""M5.07 demo step: post the lead alert with buttons to the counsellors' channel.

    python -m slack.post_alert              # posts a sample alert
    python -m slack.post_alert --print      # just prints the Block Kit JSON (paste into Block Kit Builder)
"""
import json, os, sys
from common.env import load_env
load_env()
from slack.blocks import lead_alert, crm_link

SAMPLE = {"firstname": "Fathima", "lastname": "Nasrin", "course": "Digital Marketing", "lead_score": "hot",
          "language": "ml", "phone_e164": "+919000000034", "source": "telegram",
          "reason": "Wants the January batch; asked about fees and EMI twice."}

if __name__ == "__main__":
    text, blocks = lead_alert(SAMPLE, deal_id="50120", crm_url=crm_link(os.environ.get("HUBSPOT_PORTAL_ID", "12345678"), "50120"))
    if "--print" in sys.argv:
        print(json.dumps({"blocks": blocks}, ensure_ascii=False, indent=1))
        raise SystemExit
    from slack.client import Slack
    res = Slack().post(os.environ.get("SLACK_CHANNEL", "#lead-alerts"), text, blocks)
    print("posted ok:", res["ok"], "| channel:", res["channel"], "| ts:", res["ts"])
    print("keep the ts: you need it to edit this message after a button click")
