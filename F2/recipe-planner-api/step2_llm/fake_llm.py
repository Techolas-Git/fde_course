# A pretend LLM client with the same shape as the real Gemini SDK's reply.
# Tests use it so they never use your free quota or need the internet.
from types import SimpleNamespace


class FakeClient:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0
        self.models = self              # so client.models.generate_content(...) works

    def generate_content(self, **kwargs):
        self.calls += 1
        text = self.replies.pop(0)
        return SimpleNamespace(
            text=text,
            usage_metadata=SimpleNamespace(prompt_token_count=120, candidates_token_count=len(text) // 4,
                                           thoughts_token_count=0),
        )
