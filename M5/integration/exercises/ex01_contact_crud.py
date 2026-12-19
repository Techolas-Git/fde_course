"""Ex 1 · Create, search and update a contact with a script.   python -m exercises.ex01_contact_crud
Use your own name and a made-up test phone (+91 90000 xxxxx). Run setup_properties first."""
from common.env import load_env
load_env()
from crm.hubspot import HubSpot

hs = HubSpot()
# TODO 1: create a contact with firstname, phone and phone_e164 (same value), course_interest
# TODO 2: search for it by phone_e164 and print how many results you got (expect 1)
# TODO 3: update lead_score to "warm" and print the new value from the response
