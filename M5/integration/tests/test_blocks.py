from slack.blocks import lead_alert, after_click
from slack.validate_blocks import validate

LEAD = {"firstname": "Fathima", "lastname": "Nasrin", "course": "Digital Marketing", "lead_score": "hot",
        "language": "ml", "phone_e164": "+919000000034", "reason": "Asked about EMI."}


def test_alert_is_valid_and_has_two_buttons():
    text, blocks = lead_alert(LEAD, "50120", "https://app.hubspot.com/x")
    assert validate(blocks) == ["valid"]
    actions = [b for b in blocks if b["type"] == "actions"][0]["elements"]
    assert [a["action_id"] for a in actions] == ["call_now", "mark_contacted"]
    assert all(a["value"] == "50120" for a in actions)
    assert "Fathima" in text   # fallback text for notifications


def test_after_click_removes_buttons():
    _, blocks = lead_alert(LEAD, "50120", "u")
    out = after_click(blocks, "ammu", "mark_contacted", "10:42 AM")
    assert not any(b["type"] == "actions" for b in out)
    assert "Marked contacted by ammu" in out[-1]["elements"][0]["text"]
