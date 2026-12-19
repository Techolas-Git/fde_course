"""Test doubles shaped like the three official SDKs' responses.

They let us check our translation code (roles, system prompt, usage numbers,
stream events) with no network and no API key. They record what we sent.
"""
from types import SimpleNamespace as NS


class _Status(Exception):
    def __init__(self, status_code, msg="boom"):
        super().__init__(msg)
        self.status_code = status_code


class RateLimitError(_Status):     # same class name as the SDKs use
    def __init__(self):
        super().__init__(429, "Error code: 429 - rate_limit_error")


# ---------- Anthropic shape ----------
class AnthropicDouble:
    def __init__(self, text="Namaskaram!", fail=None):
        self.sent = None
        self.text, self.fail = text, fail
        self.messages = self

    def create(self, **kw):
        self.sent = kw
        if self.fail:
            raise self.fail
        return NS(content=[NS(type="text", text=self.text)], usage=NS(input_tokens=21, output_tokens=5))

    def stream(self, **kw):
        self.sent = kw
        double = self

        class _S:
            def __enter__(s):
                return s

            def __exit__(s, *a):
                return False

            text_stream = iter(["Nama", "skaram", "!"])

            def get_final_message(s):
                return NS(usage=NS(input_tokens=21, output_tokens=5))
        return _S()


# ---------- OpenAI Responses shape ----------
class OpenAIDouble:
    def __init__(self, text="Namaskaram!"):
        self.sent = None
        self.text = text
        self.responses = self

    def create(self, **kw):
        self.sent = kw
        if kw.get("stream"):
            return iter([NS(type="response.created"),
                         NS(type="response.output_text.delta", delta="Nama"),
                         NS(type="response.output_text.delta", delta="skaram!"),
                         NS(type="response.completed", response=NS(usage=NS(input_tokens=19, output_tokens=4)))])
        return NS(output_text=self.text, usage=NS(input_tokens=19, output_tokens=4))


# ---------- Gemini (google-genai) shape ----------
class GeminiDouble:
    def __init__(self, text="Namaskaram!"):
        self.sent = None
        self.text = text
        self.models = self

    def generate_content(self, **kw):
        self.sent = kw
        return NS(text=self.text, usage_metadata=NS(prompt_token_count=17, candidates_token_count=4))

    def generate_content_stream(self, **kw):
        self.sent = kw
        return iter([NS(text="Nama", usage_metadata=None),
                     NS(text="skaram!", usage_metadata=NS(prompt_token_count=17, candidates_token_count=4))])
