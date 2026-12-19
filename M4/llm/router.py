"""Routing between models (M4.13). Four patterns, each a few lines:

  by_task        cheap/local model for easy jobs (classify), big hosted model for hard ones (answer)
  by_sensitivity messages with personal data stay on the LOCAL model; never sent to a hosted API
  fallback       try the main model; if it fails or times out, use the backup
  cascade        try the small model first; if it isn't sure, hand the job up to the big one

A "model" here is any object with .classify(text) -> (label, confidence, input_tokens, output_tokens)
and a .name. Plug in Ollama for the local one and Claude/GPT/Gemini for the hosted one.
"""
import re
from dataclasses import dataclass

from .errors import LLMError

PERSONAL = [r"\b[6-9]\d{9}\b",                    # Indian mobile number
            r"\b\d{4}\s?\d{4}\s?\d{4}\b",          # Aadhaar-like 12 digits
            r"[\w.+-]+@[\w-]+\.[\w.]+",            # email
            r"\b[A-Z]{5}\d{4}[A-Z]\b"]             # PAN


def has_personal_data(text):
    return any(re.search(p, text) for p in PERSONAL)


@dataclass
class Routed:
    label: str
    model: str
    confidence: float
    input_tokens: int
    output_tokens: int
    note: str = ""


def by_sensitivity(text, local, hosted):
    m = local if has_personal_data(text) else hosted
    label, conf, tin, tout = m.classify(text)
    return Routed(label, m.name, conf, tin, tout, "personal data -> local" if m is local else "")


def with_fallback(text, primary, backup, log=print):
    try:
        label, conf, tin, tout = primary.classify(text)
        return Routed(label, primary.name, conf, tin, tout)
    except LLMError as e:
        log(f"  {primary.name} failed ({type(e).__name__}) -> using {backup.name}")
        label, conf, tin, tout = backup.classify(text)
        return Routed(label, backup.name, conf, tin, tout, f"fallback after {type(e).__name__}")


def cascade(text, small, big, threshold=0.75):
    label, conf, tin, tout = small.classify(text)
    if conf >= threshold:
        return Routed(label, small.name, conf, tin, tout)
    label2, conf2, tin2, tout2 = big.classify(text)
    # tokens = the hosted call only (the local call costs ₹0 per token; its price is hardware and time)
    return Routed(label2, big.name, conf2, tin2, tout2, f"escalated (small was {conf:.2f} sure)")
