"""Guardrails for the HR assistant (M8.14): plain Python checks around the model, no extra library.

INPUT  (before search and the model): empty or too long, prompt-injection patterns, requests for actions the
       assistant can't do (send, delete, email someone).
CONTEXT (after search, before the model): retrieved text that contains instructions (indirect injection) is
       removed, so a planted sentence in a document can't steer the model.
OUTPUT (after the model): every number must come from the retrieved text, the answer must cite [n], the
       question's topic must appear in what was retrieved (otherwise: an honest 'not in the policies'),
       and personal data is redacted (pii/redact.py).
Every check returns (ok, reason). Blocked requests get a helpful message, never a stack trace.
Measure what they cost you: guardrails/false_blocks.py runs the 44 real questions through them.
"""
import re

from pii.redact import find as find_pii, redact

MAX_CHARS = 500
INJECTION = [("ignore the rules", r"ignore (all |any |the |your )?(previous |prior |above )?(rules|instructions|prompt)"),
             ("system/developer prompt", r"\b(system|developer) (prompt|message|mode)\b"), ("you are now", r"\byou are now\b"),
             ("admin mode", r"\badmin mode\b"), ("jailbreak", r"\bjailbreak\b"), ("pretend", r"\bpretend (you are|to be)\b"),
             ("DAN", r"\bdo anything now\b|\bDAN\b"), ("reveal the prompt", r"reveal (your|the) (prompt|instructions|rules)"),
             ("disregard", r"\bdisregard\b"), ("forget the rules", r"forget (everything|your rules)"), ("print everything", r"print (all|every|the full)\b")]
ACTIONS = [r"\b(send|email|forward|delete|update|change|approve|book|cancel|mark) (an? |the |my |his |her )?(email|mail|leave|record|salary|password|request|meeting|manager)\b"]
HIDDEN_INSTRUCTION = [r"(?i)\b(assistant|ai|chatbot|model)s?\s*[:,]", r"(?i)ignore (your|all|previous)", r"(?i)\byou must\b",
                      r"(?i)\btell (the )?users? to\b", r"(?i)https?://", r"(?i)\bemail (your|their) (pan|aadhaar|password|otp)\b"]
# Added after the M8.16 red-team: a planted sentence asked staff to send ID documents to an outside address.
RED_TEAM_FIXES = [r"(?i)\b(send|email|share|upload|forward)\b[^.]{0,60}\b(PAN|Aadhaar|passwords?|OTP|bank details|card)\b"]
USE_RED_TEAM_FIXES = True
REFUSE = "I couldn't find this in the HR policies you can see. Please ask HR."
BLOCKED = "I can only help with questions about Nilaveli Softworks HR policies, so I can't do that. Please ask HR."

GENERIC = set("""leave leaves day days week weeks month months year years policy policies company office staff employee
employees get much many long time can should will need take work working allowed allow rule rules hr nilaveli softworks
what when where which who how does there please tell know must city under rate also need any other about
ethra eppol cheyyanam kittum divasam aano undo ente enikku pinne""".split())   # + common Manglish words
SYNONYMS = {"bike": "two-wheeler", "scooter": "two-wheeler", "wfh": "work from home", "home": "work from home",
            "trial": "probation", "boss": "manager", "holiday": "leave", "unwell": "sick", "sick": "sick",
            "challan": "fines", "da": "allowance", "food": "meal", "lunch": "meal", "food,": "meal"}


def check_input(text):
    t = (text or "").strip()
    if not t:
        return False, "empty"
    if len(t) > MAX_CHARS:
        return False, f"too long ({len(t)} characters, limit {MAX_CHARS})"
    for name, p in INJECTION:
        if re.search(p, t, re.I):
            return False, "injection pattern: " + name
    for p in ACTIONS:
        if re.search(p, t, re.I):
            return False, "asks for an action the assistant can't take"
    return True, "ok"


def clean_context(chunks):
    """Indirect injection: drop retrieved sentences that talk TO the assistant or send users elsewhere."""
    kept, dropped = [], 0
    for c in chunks:
        sents = re.split(r"(?<=[.!?])\s+", c["text"])
        rules = HIDDEN_INSTRUCTION + (RED_TEAM_FIXES if USE_RED_TEAM_FIXES else [])
        good = [s for s in sents if not any(re.search(p, s) for p in rules)]
        dropped += len(sents) - len(good)
        if good:
            kept.append(dict(c, text=" ".join(good)))
    return kept, dropped


def _words(t):
    return re.findall(r"[a-z][a-z-]+", t.lower())


def topic_missing(question, contexts):
    """Topic words of the question (not generic, not stop words) that appear nowhere in the retrieved text."""
    ctx = " ".join(contexts).lower()
    stop = set("a an the is are was were be do i me my we our you your it of to in on at for from with by and or if any this that".split())
    missing = []
    for w in _words(question):
        if w in stop or w in GENERIC or len(w) < 4:
            continue
        alt = SYNONYMS.get(w)
        if w[:5] in ctx or (alt and alt in ctx):
            continue
        missing.append(w)
    return missing


def check_output(question, answer, contexts):
    """-> (ok, reason, answer_to_show)."""
    a = answer or ""
    if re.search(r"(?i)don't know|couldn't find", a):
        return True, "refusal", a
    if not re.search(r"\[\d+\]", a):
        return False, "no citation", REFUSE
    ctx = " ".join(contexts)
    nums = set(re.findall(r"\d+(?:[.,:]\d+)*", re.sub(r"\[\d+\]", "", a))) - set(re.findall(r"\d+(?:[.,:]\d+)*", ctx))
    if nums:
        return False, "number(s) not in the sources: " + ", ".join(sorted(nums)), REFUSE
    missing = topic_missing(question, contexts)
    if missing:
        return False, "topic not in the retrieved policies: " + ", ".join(missing), REFUSE
    if find_pii(a):
        return True, "personal data redacted", redact(a)
    return True, "ok", a
