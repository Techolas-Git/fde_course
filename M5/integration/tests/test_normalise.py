import json
from lead_flow.normalise import normalise

EVS = {e["event_id"]: e for e in json.load(open("data/enquiries.json", encoding="utf-8"))}


def test_form_and_telegram_same_person_same_phone():
    a, _ = normalise(EVS["evt_form_0001"])
    b, _ = normalise(EVS["evt_tg_0007"])
    assert a["phone_e164"] == b["phone_e164"] == "+919847000012"
    assert a["reply_to"]["channel"] == "email" and b["reply_to"]["channel"] == "telegram"


def test_bad_phone_reported():
    _, problems = normalise(EVS["evt_form_0008"])
    assert problems == ["phone not a valid Indian mobile"]


def test_malayalam_message_without_preference():
    ev = dict(EVS["evt_form_0009"], preferred_language=None)
    assert normalise(ev)[0]["language"] == "ml"
