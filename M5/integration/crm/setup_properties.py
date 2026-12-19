"""Create the custom properties the lead flow needs. Safe to run again: existing ones are skipped.

    python -m crm.setup_properties
"""
from common.env import load_env
load_env()
from crm.hubspot import HubSpot

PROPS = [
    ("contacts", "phone_e164", "Phone (E.164)", "string", "text", True, None),
    ("contacts", "course_interest", "Course interest", "string", "text", False, None),
    ("contacts", "lead_score", "Lead score", "enumeration", "select", False, ["Hot", "Warm", "Cold"]),
    ("contacts", "language", "Language", "enumeration", "select", False, ["En", "Ml"]),
    ("contacts", "lead_source", "Lead source", "string", "text", False, None),
    ("contacts", "consent_given", "Consent given", "enumeration", "booleancheckbox", False, ["True", "False"]),
    ("deals", "enquiry_key", "Enquiry key", "string", "text", True, None),
    ("deals", "last_enquiry_at", "Last enquiry at", "string", "text", False, None),
    ("deals", "assigned_counsellor", "Assigned counsellor", "string", "text", False, None),
]

if __name__ == "__main__":
    hs = HubSpot()
    for obj, name, label, t, f, uniq, opts in PROPS:
        print(f"{obj:9} {name:16} unique={str(uniq):5} -> {hs.create_property(obj, name, label, t, f, uniq, opts)}")
