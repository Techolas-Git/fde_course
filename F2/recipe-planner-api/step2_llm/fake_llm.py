# A pretend LLM client with the same shape as the real SDK's reply.
# Tests use it so they never spend money or need the internet.
from types import SimpleNamespace


class FakeClient:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0
        self.messages = self            # so client.messages.create(...) works

    def create(self, **kwargs):
        self.calls += 1
        text = self.replies.pop(0)
        return SimpleNamespace(
            content=[SimpleNamespace(text=text)],
            usage=SimpleNamespace(input_tokens=120, output_tokens=len(text) // 4),
        )
