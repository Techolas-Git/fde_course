"""M5.06 lab: create a contact, search by phone, update a property, move a deal to a new stage.

    python -m crm.lab_crud
"""
from common.env import load_env
load_env()
from crm.hubspot import HubSpot, HubSpotError

if __name__ == "__main__":
    hs = HubSpot()
    stages = hs.deal_stages()

    # 1. create
    c = hs.create("contacts", {"firstname": "Arjun", "lastname": "Nair", "phone": "+919000000021",
                               "phone_e164": "+919000000021", "course_interest": "Full-Stack Web"})
    print("1 created contact", c["id"])

    # 2. search by phone
    hits = hs.search("contacts", "phone_e164", "+919000000021", ["firstname", "course_interest"])
    print("2 search found", len(hits), "->", hits[0]["properties"]["firstname"], "/", hits[0]["properties"]["course_interest"])

    # 3. update one property
    u = hs.update("contacts", c["id"], {"lead_score": "hot"})
    print("3 lead_score is now", u["properties"]["lead_score"])

    # 4. a deal, then move it to the next stage (by stage ID, not label)
    d = hs.create("deals", {"dealname": "Arjun – Full-Stack Web", "pipeline": "default",
                            "dealstage": stages["New enquiry"], "enquiry_key": "+919000000021|full-stack web"})
    hs.associate_deal_contact(d["id"], c["id"])
    m = hs.update("deals", d["id"], {"dealstage": stages["Contacted"]})
    print("4 deal", d["id"], "stage:", d["properties"]["dealstage"], "->", m["properties"]["dealstage"])

    # 5. the mistake everyone makes once: creating again instead of upserting
    try:
        hs.create("contacts", {"firstname": "Arjun", "phone_e164": "+919000000021"})
    except HubSpotError as e:
        print("5 create again ->", e)

    # 6. and using the stage LABEL instead of its ID
    try:
        hs.update("deals", d["id"], {"dealstage": "Contacted"})
    except HubSpotError as e:
        print("6 label as stage ->", e)
