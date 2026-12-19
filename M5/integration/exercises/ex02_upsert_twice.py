"""Ex 2 · Upsert the same person twice and prove there is one record.   python -m exercises.ex02_upsert_twice
The two submissions write the phone differently. Normalise first, then upsert on phone_e164."""
from common.env import load_env
load_env()
from crm.hubspot import HubSpot
from crm.phone import to_e164_in

submissions = [
    {"firstname": "Devika", "phone": "90000 00067", "course_interest": "Data Analytics"},
    {"firstname": "Devika", "phone": "+91-90000-00067", "course_interest": "Data Analytics", "lead_score": "hot"},
]
hs = HubSpot()
# TODO: for each submission, build properties with phone_e164 = to_e164_in(phone) and call hs.upsert(...)
#       print the id and the "new" flag each time; finally search phone_e164 and print the count (expect 1)
