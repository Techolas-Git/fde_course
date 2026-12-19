"""Write one lead into the CRM without ever creating duplicates.

Contact: upsert on phone_e164 (a custom property marked unique).
Deal:    find-or-create on enquiry_key = phone_e164 + course (also unique).
         We do NOT use upsert for the deal, because an upsert would overwrite the stage:
         a repeat enquiry must not push "Contacted" back to "New enquiry".
"""
import datetime
from crm.hubspot import HubSpotError

CONTACT_PROPS = ["firstname", "lastname", "email", "phone", "phone_e164", "course_interest",
                 "lead_score", "language", "lead_source", "consent_given"]


def enquiry_key(phone_e164, course):
    return f"{phone_e164}|{course.strip().lower()}"


def upsert_lead(hs, lead, stage_id):
    """lead: dict with firstname, lastname?, email?, phone_e164, course, lead_score, language, source, consent."""
    contact_props = {
        "firstname": lead["firstname"], "lastname": lead.get("lastname") or "",
        "phone": lead["phone_e164"], "phone_e164": lead["phone_e164"],
        "course_interest": lead["course"], "lead_score": lead.get("lead_score", "warm"),
        "language": lead.get("language", "en"), "lead_source": lead.get("source", "web_form"),
        "consent_given": "true" if lead.get("consent") else "false",
    }
    if lead.get("email"):
        contact_props["email"] = lead["email"].strip().lower()
    c = hs.upsert("contacts", "phone_e164", [contact_props])[0]

    key = enquiry_key(lead["phone_e164"], lead["course"])
    now = lead.get("received_at") or datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    found = hs.search("deals", "enquiry_key", key, ["dealname", "dealstage"])
    deal_new = False
    if found:
        deal = hs.update("deals", found[0]["id"], {"last_enquiry_at": now})
    else:
        try:
            deal = hs.create("deals", {"dealname": f"{lead['firstname']} – {lead['course']}", "pipeline": "default",
                                       "dealstage": stage_id, "enquiry_key": key, "last_enquiry_at": now})
            deal_new = True
        except HubSpotError as e:  # someone else created it a moment ago: the unique key saved us
            if e.status != 409:
                raise
            deal = hs.update("deals", hs.search("deals", "enquiry_key", key)[0]["id"], {"last_enquiry_at": now})
    hs.associate_deal_contact(deal["id"], c["id"])
    return {"contact_id": c["id"], "contact_new": c.get("new", False), "deal_id": deal["id"], "deal_new": deal_new,
            "deal_stage": deal["properties"].get("dealstage")}
