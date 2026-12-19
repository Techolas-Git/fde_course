"""Ask for JSON -> parse -> validate -> retry ONCE with the error -> or fail clearly.

Never trust model output just because you asked for JSON. Even with a provider's
native JSON mode, check the values (a date in the past, a phone with 9 digits).
Retry once, telling the model exactly what was wrong. Never retry forever: after
one retry we stop and raise ExtractionFailed, and the app asks the customer instead.
"""
import json
import re
from dataclasses import dataclass, field
from typing import Any, List

from pydantic import ValidationError

from llm import Message


class ExtractionFailed(Exception):
    def __init__(self, msg, raw, errors):
        super().__init__(msg)
        self.raw, self.errors = raw, errors


@dataclass
class Extraction:
    value: Any                       # the validated Pydantic object
    attempts: int                    # 1 = first try worked, 2 = needed the retry
    replies: List = field(default_factory=list)

    @property
    def input_tokens(self):
        return sum(r.input_tokens for r in self.replies)

    @property
    def output_tokens(self):
        return sum(r.output_tokens for r in self.replies)


def parse_json(text):
    """Get one JSON object out of a reply. Copes with ```json fences and a sentence before it."""
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", t, re.S)          # the first {...} block
        if m:
            return json.loads(m.group(0))
        raise ValueError("no JSON object in the reply")


def short_errors(e):
    """Turn an exception into one short line the model (and a human) can act on."""
    if isinstance(e, ValidationError):
        return "; ".join(f"{'.'.join(map(str, err['loc'])) or 'object'}: {err['msg']}" for err in e.errors())
    return str(e)


def extract(llm, schema_cls, prompt, system="", retries=1, log=print):
    """prompt: the rendered prompt (task + rules + the customer's message)."""
    schema = schema_cls.model_json_schema()
    messages = [Message("user", prompt)]
    replies = []
    for attempt in range(1, retries + 2):
        r = llm.chat_json(messages, schema=schema, name=schema_cls.__name__, system=system)
        replies.append(r)
        try:
            value = schema_cls.model_validate(parse_json(r.text))
            return Extraction(value, attempt, replies)
        except (ValueError, ValidationError) as e:
            err = short_errors(e)
            log(f"  attempt {attempt}: invalid -> {err}")
            messages = messages + [Message("assistant", r.text),
                                   Message("user", f"Your JSON was not valid: {err}. "
                                                   "Reply again with the corrected JSON object only.")]
    raise ExtractionFailed(f"{schema_cls.__name__}: still invalid after {retries + 1} tries", r.text, err)
