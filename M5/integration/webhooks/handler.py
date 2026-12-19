"""M5.08 reference handler: one lead event -> CRM contact + deal + one Slack alert.

safe=True  (the fix):    claim the event id, upsert the contact, find-or-create the deal, alert once per lead per day
safe=False (the bug):    create a contact, create a deal, alert, every single time the event arrives
"""
import datetime, os
from crm.hubspot import HubSpot, HubSpotError
from crm.phone import to_e164_in
from crm.crm_writer import upsert_lead
from slack.blocks import lead_alert, crm_link
from slack.client import Slack

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))


def lead_from_event(ev):
    first, _, last = ev["name"].strip().partition(" ")
    return {"firstname": first, "lastname": last, "email": ev.get("email"), "phone_e164": to_e164_in(ev["phone"]),
            "course": ev["course"], "language": ev.get("preferred_language", "en"), "consent": ev.get("consent", False),
            "source": ev.get("source", "web_form"), "lead_score": ev.get("lead_score", "warm"),
            "reason": ev.get("reason", "Form enquiry")}


def handle(ev, store=None, safe=True, log=print):
    hs, sl = HubSpot(verbose=False), Slack()
    lead = lead_from_event(ev)
    channel = os.environ.get("SLACK_CHANNEL", "C0LEADS")
    if not safe:  # ── the naive version ──
        try:
            c = hs.create("contacts", {"firstname": lead["firstname"], "phone": lead["phone_e164"]})
            cid = c["id"]
        except HubSpotError as e:
            cid = "?"
            log(f"  naive: contact create failed: {e}")
        d = hs.create("deals", {"dealname": f"{lead['firstname']} – {lead['course']}", "pipeline": "default",
                                "dealstage": hs.deal_stages()["New enquiry"]})
        text, blocks = lead_alert(lead, d["id"], crm_link("12345678", d["id"]))
        sl.post(channel, text, blocks)
        log(f"  naive: contact {cid}, deal {d['id']}, alert posted")
        return
    # ── the idempotent version ──
    if not store.claim_event(ev["event_id"], ev.get("source", "web_form")):
        log(f"  {ev['event_id']}: seen before -> skipped")
        return
    r = upsert_lead(hs, lead, hs.deal_stages()["New enquiry"])
    alert_key = f"{lead['phone_e164']}|{lead['course'].lower()}|{datetime.datetime.now(IST):%Y-%m-%d}"
    if store.claim_alert(alert_key):
        try:
            text, blocks = lead_alert(lead, r["deal_id"], crm_link("12345678", r["deal_id"]))
            res = sl.post(channel, text, blocks)
            store.save_alert_ts(alert_key, res["ts"])
            alerted = "posted " + res["ts"]
        except Exception:
            store.release_alert(alert_key)  # let a retry try again
            raise
    else:
        alerted = "already alerted today"
    store.finish_event(ev["event_id"], "done", r)
    log(f"  {ev['event_id']}: contact {r['contact_id']} (new={r['contact_new']}), deal {r['deal_id']} (new={r['deal_new']}), alert {alerted}")
