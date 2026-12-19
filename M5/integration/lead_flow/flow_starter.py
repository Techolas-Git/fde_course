"""Lead-to-enrolment v0 — STARTER (Days 4–5). Fill in the TODOs, or build the same steps in n8n.
Every helper you need already exists in this repo; your job is to wire them together safely.

    python -m lead_flow.flow_starter data/enquiries.json
"""
import datetime as dt, json, os, sys
from common.env import load_env
load_env()
from lead_flow.normalise import normalise
from lead_flow.qualify import qualify
from lead_flow.reply import reply_text, send_reply
from lead_flow.hours import is_open, next_open, IST
from crm.hubspot import HubSpot
from crm.crm_writer import upsert_lead
from slack.blocks import lead_alert, crm_link
from slack.client import Slack
from idem.store import Store


def process_lead(ev, store, hs, sl, now):
    lead, problems = normalise(ev)
    if problems:
        return {"event_id": ev.get("event_id"), "status": "rejected", "problems": problems}

    # TODO 1  idempotency: claim lead["event_id"] in the store; if it was seen before, return status "duplicate_event"

    # TODO 2  qualify with the LLM (qualify(lead)) — it is already checked and falls back safely.
    #         Copy course, score -> lead_score, reason onto the lead. Log if q.get("fallback").

    # TODO 3  reply in the lead's language: reply_text(lead, course, is_open(now)) then send_reply(lead, text)

    # TODO 4  CRM: upsert_lead(hs, lead, stage_id_for_"New enquiry")  -> contact + deal, no duplicates

    # TODO 5  alert: alert_key = phone|course|date
    #         - open now  -> claim_alert(alert_key) then post lead_alert(...) to Slack, save the ts
    #         - closed    -> queue_alert(alert_key, payload, next_open(now))
    #         - already alerted today (e.g. same person on Telegram) -> reply in the thread instead

    # TODO 6  store.finish_event(event_id, "done", summary) and return the summary
    raise NotImplementedError("finish the TODOs")


if __name__ == "__main__":
    st, hs, sl = Store(), HubSpot(verbose=False), Slack()
    st.setup()
    for ev in json.load(open(sys.argv[1], encoding="utf-8")):
        now = dt.datetime.fromisoformat(ev["received_at"]).astimezone(IST)
        print(process_lead(ev, st, hs, sl, now))
