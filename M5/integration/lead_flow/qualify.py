"""LLM lead qualification as structured output, CHECKED before use, with a safe default if anything fails.

Providers:
  anthropic  -> real model through the Messages API (needs ANTHROPIC_API_KEY and LLM_MODEL in .env)
  scripted   -> a rule-based stand-in so tests and offline practice run without a key. NOT a model.
"""
import json, os, re
import httpx

COURSES = ["Data Analytics", "Full-Stack Web", "Digital Marketing", "AI Engineering", "Python Basics"]
SYSTEM = f"""You qualify enquiries for Malabar Skill Academy, a training institute in Kozhikode.
Return ONLY a JSON object with these keys:
  "course": one of {COURSES} or "unknown"
  "score": "hot" (wants to join within a month, asks about fees/batches/joining) | "warm" (interested, no timeline) | "cold" (just browsing, unclear)
  "language": "en" or "ml" (the language the person wrote in; Manglish counts as "en")
  "urgency": "today" | "this_week" | "later"
  "reason": one sentence, max 140 characters, in English
Never invent facts that are not in the message."""


class QualifyError(Exception):
    pass


def check(out, form_course=None):
    """Validate the model's JSON. Raise QualifyError on anything unexpected."""
    if not isinstance(out, dict):
        raise QualifyError("not a JSON object")
    need = {"course", "score", "language", "urgency", "reason"}
    if need - out.keys():
        raise QualifyError(f"missing keys: {sorted(need - out.keys())}")
    if out["course"] not in COURSES + ["unknown"]:
        raise QualifyError(f"unknown course {out['course']!r}")
    if out["score"] not in ("hot", "warm", "cold"):
        raise QualifyError(f"bad score {out['score']!r}")
    if out["language"] not in ("en", "ml"):
        raise QualifyError(f"bad language {out['language']!r}")
    if out["urgency"] not in ("today", "this_week", "later"):
        raise QualifyError(f"bad urgency {out['urgency']!r}")
    if not isinstance(out["reason"], str) or not 0 < len(out["reason"]) <= 140:
        raise QualifyError("reason missing or too long")
    if out["course"] == "unknown" and form_course in COURSES:
        out["course"] = form_course  # the form's own dropdown wins over a vague model answer
    return out


def safe_default(lead, why):
    return {"course": lead.get("course") if lead.get("course") in COURSES else "unknown", "score": "warm",
            "language": lead.get("language", "en"), "urgency": "this_week",
            "reason": "Auto-qualification unavailable; treat as warm and call.", "fallback": True, "fallback_why": why}


def parse_json(text):
    m = re.search(r"\{.*\}", text, re.S)  # models sometimes wrap JSON in prose or ```json fences
    if not m:
        raise QualifyError("no JSON in reply")
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError as e:
        raise QualifyError(f"invalid JSON: {e.msg}")


def call_anthropic(lead):
    r = httpx.post("https://api.anthropic.com/v1/messages", timeout=20.0, headers={
        "x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"},
        json={"model": os.environ["LLM_MODEL"], "max_tokens": 200, "system": SYSTEM,
              "messages": [{"role": "user", "content": f"Course picked on form: {lead.get('course') or 'none'}\nMessage: {lead['message']}"}]})
    r.raise_for_status()
    return r.json()["content"][0]["text"]


def call_scripted(lead):
    """Rule-based stand-in (offline). Mimics a model reply, including the occasional bad one."""
    msg = lead["message"].lower()
    if "force-junk" in msg:
        return "Sure! Here is the lead: hot hot hot"
    if "force-timeout" in msg:
        raise httpx.TimeoutException("model timed out")
    hot = any(w in msg for w in ["fee", "fees", "emi", "join", "batch", "placement", "this month", "ഫീസ്", "ബാച്ച്", "interested", "corporate"])
    cold = (any(w in msg for w in ["just checking", "for now"]) or msg.strip() in ("hi", "hello")) and not hot
    score = "hot" if hot else "cold" if cold else "warm"
    urgency = "today" if any(w in msg for w in ["this month", "today", "call after"]) else "this_week" if hot else "later"
    lang = "ml" if re.search(r"[ഀ-ൿ]", lead["message"]) else "en"
    reason = {"hot": "Asks about fees, batches or joining soon.", "warm": "Interested but no timeline yet.",
              "cold": "Browsing; no clear intent."}[score]
    return "```json\n" + json.dumps({"course": lead.get("course") or "unknown", "score": score, "language": lang,
                                    "urgency": urgency, "reason": reason}) + "\n```"


def qualify(lead, provider=None):
    provider = provider or os.environ.get("LLM_PROVIDER", "scripted")
    try:
        raw = call_anthropic(lead) if provider == "anthropic" else call_scripted(lead)
        return check(parse_json(raw), lead.get("course"))
    except (QualifyError, httpx.TimeoutException, httpx.HTTPStatusError, KeyError) as e:
        return safe_default(lead, f"{type(e).__name__}: {e}")
