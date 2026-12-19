"""Turn a form or Telegram enquiry into one clean lead shape (the field mapping, in code)."""
import re
from crm.phone import to_e164_in

MALAYALAM = re.compile(r"[ഀ-ൿ]")


def detect_language(text, preferred=None):
    if preferred in ("en", "ml"):
        return preferred
    return "ml" if text and MALAYALAM.search(text) else "en"


def from_form(ev):
    first, _, last = (ev.get("name") or "").strip().partition(" ")
    return {"event_id": ev["event_id"], "source": "web_form", "firstname": first.title(), "lastname": last.title(),
            "email": (ev.get("email") or "").strip().lower() or None, "phone_e164": to_e164_in(ev.get("phone")),
            "course": (ev.get("course") or "").strip(), "message": (ev.get("message") or "").strip(),
            "language": detect_language(ev.get("message"), ev.get("preferred_language")),
            "consent": bool(ev.get("consent")), "received_at": ev.get("received_at"),
            "reply_to": {"channel": "email", "address": (ev.get("email") or "").strip().lower() or None}}


def from_telegram(ev):
    """Telegram leads arrive as messages; the bot asks for the phone with a 'share contact' button."""
    first, _, last = (ev.get("name") or "").strip().partition(" ")
    return {"event_id": ev["event_id"], "source": "telegram", "firstname": first.title(), "lastname": last.title(),
            "email": None, "phone_e164": to_e164_in(ev.get("phone")), "course": (ev.get("course") or "").strip(),
            "message": (ev.get("message") or "").strip(), "language": detect_language(ev.get("message"), ev.get("preferred_language")),
            "consent": bool(ev.get("consent")), "received_at": ev.get("received_at"),
            "reply_to": {"channel": "telegram", "chat_id": ev.get("chat_id", 0)}}


def normalise(ev):
    lead = from_telegram(ev) if ev.get("source") == "telegram" else from_form(ev)
    problems = []
    if not lead["phone_e164"]:
        problems.append("phone not a valid Indian mobile")
    if not lead["firstname"]:
        problems.append("name missing")
    return lead, problems
