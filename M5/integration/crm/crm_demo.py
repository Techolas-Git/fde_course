"""M5.06 demo step: one enquiry -> a contact + a deal in the CRM. Run it twice: still one of each.

    python -m crm.crm_demo
"""
from common.env import load_env
load_env()
from crm.hubspot import HubSpot
from crm.phone import to_e164_in
from crm.crm_writer import upsert_lead

enquiry = {  # what the M5.01 web form sends (course-made test lead)
    "name": "Anjali Menon", "phone": "98470 00012", "email": "Anjali.Menon@example.in",
    "course": "Data Analytics", "preferred_language": "en", "consent": True,
}

if __name__ == "__main__":
    hs = HubSpot()
    stages = hs.deal_stages()                       # {"New enquiry": "appointmentscheduled", ...}
    first, _, last = enquiry["name"].partition(" ")
    lead = {"firstname": first, "lastname": last, "email": enquiry["email"],
            "phone_e164": to_e164_in(enquiry["phone"]), "course": enquiry["course"],
            "language": enquiry["preferred_language"], "consent": enquiry["consent"], "source": "web_form"}
    for run in (1, 2):
        r = upsert_lead(hs, lead, stages["New enquiry"])
        print(f"run {run}: contact {r['contact_id']} new={r['contact_new']} | deal {r['deal_id']} new={r['deal_new']} stage={r['deal_stage']}")
    print("contacts with this phone:", len(hs.search("contacts", "phone_e164", lead["phone_e164"])))
    print("API calls made:", hs.calls)
