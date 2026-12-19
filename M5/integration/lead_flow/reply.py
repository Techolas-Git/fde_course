"""The instant reply, in the lead's language. Templates are fixed text (no LLM), so they never say something odd."""
import os
import httpx

TEMPLATES = {
    "en": {"open": "Hi {name}, thank you for your enquiry about {course} at Malabar Skill Academy. "
                   "A counsellor will call you within 2 hours. – Admissions team",
           "closed": "Hi {name}, thank you for your enquiry about {course} at Malabar Skill Academy. "
                     "Our office is closed now; a counsellor will call you after 9 AM. – Admissions team"},
    "ml": {"open": "നമസ്കാരം {name}, {course} കോഴ്സിനെക്കുറിച്ച് അന്വേഷിച്ചതിന് നന്ദി. "
                   "ഞങ്ങളുടെ കൗൺസിലർ 2 മണിക്കൂറിനുള്ളിൽ നിങ്ങളെ വിളിക്കും. – മലബാർ സ്കിൽ അക്കാദമി",
           "closed": "നമസ്കാരം {name}, {course} കോഴ്സിനെക്കുറിച്ച് അന്വേഷിച്ചതിന് നന്ദി. "
                     "ഓഫീസ് ഇപ്പോൾ അടച്ചിരിക്കുന്നു; രാവിലെ 9 മണിക്ക് ശേഷം കൗൺസിലർ വിളിക്കും. – മലബാർ സ്കിൽ അക്കാദമി"},
}


def reply_text(lead, course, is_open):
    lang = lead.get("language") if lead.get("language") in TEMPLATES else "en"
    course = course if course and course != "unknown" else ("your course" if lang == "en" else "ഞങ്ങളുടെ")
    return TEMPLATES[lang]["open" if is_open else "closed"].format(name=lead["firstname"], course=course)


def send_reply(lead, text):
    """Telegram leads get a Telegram message; form leads an email (Gmail node in n8n; here we only log it)."""
    to = lead["reply_to"]
    if to["channel"] == "telegram":
        base = os.environ.get("TELEGRAM_API_BASE", "https://api.telegram.org").rstrip("/")
        r = httpx.post(f"{base}/bot{os.environ.get('TELEGRAM_BOT_TOKEN', '')}/sendMessage", json={"chat_id": to["chat_id"], "text": text})
        return "telegram " + ("sent" if r.json().get("ok") else "FAILED")
    if to.get("address"):
        return f"email queued to {to['address']}"
    return "no reply channel"
