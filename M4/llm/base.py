"""The one small interface every provider hides behind.

An app talks to `LLMClient`, never to a provider's SDK directly. To switch from
Claude to GPT or Gemini you change one setting (LLM_PROVIDER), not your app.
"""
from dataclasses import dataclass, field
from typing import Iterator, List, Optional


@dataclass
class Message:
    role: str      # "user" or "assistant" (the app's words; each provider renames them)
    content: str


@dataclass
class Reply:
    text: str
    input_tokens: int
    output_tokens: int
    model: str
    provider: str
    seconds: float = 0.0          # total time for the call
    first_token_seconds: Optional[float] = None  # streaming only


@dataclass
class StreamResult:
    """Filled in while a stream runs; complete when the stream ends."""
    text: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    first_token_seconds: Optional[float] = None
    seconds: float = 0.0
    model: str = ""
    provider: str = ""


def schema_instructions(schema: dict) -> str:
    """Text we add to the system prompt when a provider has no native JSON mode."""
    import json
    return ("\n\nReply with ONE JSON object only: no prose, no code fences. "
            "It must match this JSON schema:\n" + json.dumps(schema, ensure_ascii=False))


class LLMClient:
    """Base class. Each provider subclass fills in `chat` and `stream` (M4.02)
    and may override `chat_json` with its native structured-output feature (M4.07)."""
    provider = "base"

    def __init__(self, model: str, timeout: float = 30.0):
        self.model = model
        self.timeout = timeout

    def chat(self, messages: List[Message], system: str = "", temperature: float = 0.3,
             max_tokens: int = 500) -> Reply:
        raise NotImplementedError

    def stream(self, messages: List[Message], system: str = "", temperature: float = 0.3,
               max_tokens: int = 500, result: Optional[StreamResult] = None) -> Iterator[str]:
        """Yield text pieces as they arrive. Usage numbers land in `result` at the end."""
        raise NotImplementedError

    def chat_json(self, messages: List[Message], schema: dict, name: str = "result", system: str = "",
                  temperature: float = 0.0, max_tokens: int = 500) -> Reply:
        """Ask for JSON that matches `schema`. Returns a Reply whose text SHOULD be JSON.

        The base version only asks in words (the schema goes into the system prompt).
        Providers with a native structured-output feature override this. Either way:
        ALWAYS validate the text yourself (structured/extract.py does it with Pydantic).
        """
        return self.chat(messages, system=system + schema_instructions(schema),
                         temperature=temperature, max_tokens=max_tokens)
