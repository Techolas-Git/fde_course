"""M4.07: one retry with the error message, then a CLEAR failure. Never retry forever.

    python3 structured_demos/fail_cleanly.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import Reply
from llm.base import LLMClient
from structured import Booking, ExtractionFailed, extract


class Stubborn(LLMClient):
    """A stand-in model that keeps sending the same broken JSON."""
    provider = "stub"

    def __init__(self):
        super().__init__("stub")
        self.calls = 0

    def chat(self, messages, system="", temperature=0.0, max_tokens=500):
        self.calls += 1
        return Reply('{"date": "15/12/2026", "time": "8 pm", "party_size": "four", "language": "en"}', 50, 20, "stub", "stub")


llm = Stubborn()
try:
    extract(llm, Booking, "Table for four tomorrow 8 pm")
except ExtractionFailed as e:
    print(f"Gave up after {llm.calls} calls. Last error: {e.errors}")
    print("App says: Sorry, I couldn't read that booking. Could you send the date, time and number of people?")
