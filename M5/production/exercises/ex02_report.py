"""Exercise 2 (sync jobs): a reconciliation report with counts on BOTH sides.

Given the form's submissions and the CRM's contacts, report:
  form_count, crm_count, in_both, missing_in_crm (in the form, not the CRM), extra_in_crm (in the CRM, not the form)
Match people by NORMALISED phone (+91XXXXXXXXXX). Watch out: "98470 12345" and "+919847012345" are the same person.
TODO: write reconcile(form, crm) and print the report exactly like the expected output in the Exercises doc.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common.phone import normalise_phone  # noqa: E402,F401

FORM = [{"id": "F-1", "name": "Anjali Nair", "phone": "98470 12345"}, {"id": "F-2", "name": "Arjun Menon", "phone": "+91-94470-22222"},
        {"id": "F-3", "name": "Fathima Rahman", "phone": "09447033333"}, {"id": "F-4", "name": "Rahul K", "phone": "+919447044444"},
        {"id": "F-5", "name": "Sneha Varghese", "phone": "9447055555"}]
CRM = [{"id": "1001", "phone": "+919847012345"}, {"id": "1002", "phone": "+919447022222"}, {"id": "1003", "phone": "+919447044444"},
       {"id": "1004", "phone": "+919400099999"}]


def reconcile(form, crm):
    raise NotImplementedError  # TODO


if __name__ == "__main__":
    r = reconcile(FORM, CRM)
    print(r)
