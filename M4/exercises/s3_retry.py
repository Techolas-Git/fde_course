"""S3 starter: write extract_with_one_retry() WITHOUT looking at structured/extract.py.

Rules: parse the reply as JSON and validate it with the schema. If that fails, send ONE retry
that includes the error message. If the retry fails too, raise GaveUp. Never a third call.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pydantic import ValidationError

from llm import Message, Reply
from llm.base import LLMClient
from structured import Booking


class GaveUp(Exception):
    pass


def extract_with_one_retry(llm, schema_cls, prompt):
    # TODO
    raise NotImplementedError


class Script(LLMClient):
    provider = "script"

    def __init__(self, texts):
        super().__init__("script")
        self.texts, self.calls = list(texts), []

    def chat(self, messages, system="", temperature=0.0, max_tokens=500):
        self.calls.append(messages)
        return Reply(self.texts.pop(0), 1, 1, "fake-model", "script")

    chat_json = lambda self, messages, schema, name="", system="", **k: self.chat(messages, system)


GOOD = '{"name": "Arun", "phone": null, "date": "2026-12-19", "time": "13:00", "party_size": 3, "language": "ml"}'

if __name__ == "__main__":
    a = Script([GOOD]); print("first try:", extract_with_one_retry(a, Booking, "m").party_size, len(a.calls), "call")
    b = Script(['{"party_size": "three", "language": "ml"}', GOOD])
    print("retry:", extract_with_one_retry(b, Booking, "m").party_size, len(b.calls), "calls; error sent back:",
          "party_size" in b.calls[1][-1].content)
    c = Script(["oops", "oops again", GOOD])
    try:
        extract_with_one_retry(c, Booking, "m")
    except GaveUp as e:
        print("gave up after", len(c.calls), "calls:", e)
