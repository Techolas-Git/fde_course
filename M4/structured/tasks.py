"""The two extraction tasks of M4.07, built from the prompt TEMPLATES in prompts/."""
from datetime import date

from prompts.loader import load_prompt
from .extract import extract
from .schemas import Booking, Triage

LAB_TODAY = date(2026, 12, 14)   # the lab's fixed "today" (a Monday), so everyone's expected answers match


def booking_prompt(message, today=LAB_TODAY, business="Pepper Tree Restaurant, Kochi (a made-up restaurant)", version="v1"):
    return load_prompt("booking_extract", version).render(
        business=business, today=today.isoformat(), weekday=today.strftime("%A"), message=message)


def triage_prompt(message, store_name="Nila Kart", version="v1"):
    return load_prompt("intent_classify", version).render(store_name=store_name, message=message)


def extract_booking(llm, message, today=LAB_TODAY, log=print):
    return extract(llm, Booking, booking_prompt(message, today), log=log)


def triage(llm, message, log=print):
    return extract(llm, Triage, triage_prompt(message), log=log)
