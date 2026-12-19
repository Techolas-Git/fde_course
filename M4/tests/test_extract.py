import pytest

from llm import Reply
from llm.base import LLMClient
from structured import Booking, ExtractionFailed, extract, parse_json


class Script(LLMClient):
    provider = "script"

    def __init__(self, texts):
        super().__init__("script")
        self.texts, self.seen = list(texts), []

    def chat(self, messages, system="", temperature=0.0, max_tokens=500):
        self.seen.append(messages)
        return Reply(self.texts.pop(0), 10, 10, "fake-model", "script")


GOOD = '{"name": "Riya", "phone": null, "date": "2026-12-14", "time": "21:00", "party_size": 2, "language": "manglish"}'


def test_parse_json_copes_with_fences_and_prose():
    assert parse_json("```json\n{\"a\": 1}\n```") == {"a": 1}
    assert parse_json("Sure! Here it is: {\"a\": 1} Hope that helps") == {"a": 1}
    with pytest.raises(ValueError):
        parse_json("no json here")


def test_first_try():
    ex = extract(Script([GOOD]), Booking, "msg", log=lambda *_: None)
    assert ex.attempts == 1 and ex.value.party_size == 2


def test_one_retry_sends_the_error_back():
    llm = Script([GOOD.replace('"21:00"', '"9 pm"'), GOOD])
    ex = extract(llm, Booking, "msg", log=lambda *_: None)
    assert ex.attempts == 2
    retry_msg = llm.seen[1][-1].content
    assert "time" in retry_msg and "not valid" in retry_msg


def test_gives_up_after_one_retry():
    llm = Script(["nope", "still nope", GOOD])
    with pytest.raises(ExtractionFailed):
        extract(llm, Booking, "msg", log=lambda *_: None)
    assert len(llm.seen) == 2          # never a third call
