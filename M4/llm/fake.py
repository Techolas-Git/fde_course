"""An offline stand-in model, so you can build and test with no API key and no cost.

It is NOT a real model: it answers from a few canned rules and counts tokens
roughly. Use it to test your plumbing (retries, streaming, memory, cost logging),
then switch LLM_PROVIDER to a real one.
"""
import re
import time

from .base import LLMClient, Reply, StreamResult
from .errors import RateLimited


def rough_tokens(text: str) -> int:
    """Very rough count: ~4 characters per token for English; Malayalam script costs
    about 2x English for the same meaning on modern tokenizers. Real counts come from
    the API's usage numbers."""
    malayalam = len(re.findall(r"[ഀ-ൿ]", text))
    other = len(text) - malayalam
    return max(1, round(other / 4 + malayalam / 2))


class FakeClient(LLMClient):
    provider = "fake"

    def __init__(self, model="fake-model", timeout=30.0, first_token_delay=0.35, per_token_delay=0.03,
                 fail_times=0, sleep=time.sleep):
        super().__init__(model, timeout)
        self.first_token_delay = first_token_delay
        self.per_token_delay = per_token_delay
        self.fail_times = fail_times   # raise RateLimited this many times first (to practise backoff)
        self.calls = 0
        self.sleep = sleep

    # --- the "model" -----------------------------------------------------
    def _answer(self, messages, system):
        last = messages[-1].content.lower() if messages else ""
        history = " ".join(m.content for m in messages[:-1] if m.role == "user")
        name = re.search(r"my name is (\w+)", history, re.I)
        if "my name" in last and ("what" in last or "remember" in last):
            return f"Your name is {name.group(1)}." if name else "I don't know your name yet. You haven't told me."
        if "return" in last and "return" in system.lower():
            return "You can return unopened items within 7 days of delivery. Refunds reach your original payment method in 5–7 working days."
        if "deliver" in last:
            return "Delivery takes 1–2 days in Kochi, 2–4 days elsewhere in Kerala, and 4–7 days for the rest of India."
        if "where is my order" in last or "order" in last:
            return "I can't see order details yet. Please share your order number and our team will check it for you."
        return "Thanks for your message. A team member will reply soon."

    def _maybe_fail(self):
        self.calls += 1
        if self.calls <= self.fail_times:
            raise RateLimited("429 Too Many Requests (fake)")

    def chat(self, messages, system="", temperature=0.3, max_tokens=500):
        t0 = time.perf_counter()
        self._maybe_fail()
        text = self._answer(messages, system)
        self.sleep(self.first_token_delay + self.per_token_delay * rough_tokens(text))
        tin = rough_tokens(system) + sum(rough_tokens(m.content) for m in messages)
        return Reply(text, tin, rough_tokens(text), self.model, self.provider, round(time.perf_counter() - t0, 3))

    def stream(self, messages, system="", temperature=0.3, max_tokens=500, result=None):
        result = result if result is not None else StreamResult()
        result.model, result.provider = self.model, self.provider
        t0 = time.perf_counter()
        self._maybe_fail()
        text = self._answer(messages, system)
        self.sleep(self.first_token_delay)
        for piece in re.findall(r"\S+\s*", text):
            if result.first_token_seconds is None:
                result.first_token_seconds = round(time.perf_counter() - t0, 3)
            result.text += piece
            yield piece
            self.sleep(self.per_token_delay)
        result.input_tokens = rough_tokens(system) + sum(rough_tokens(m.content) for m in messages)
        result.output_tokens = rough_tokens(text)
        result.seconds = round(time.perf_counter() - t0, 3)
