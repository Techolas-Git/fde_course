"""One class per provider. Each one translates our Message list into that
provider's format, calls its official Python SDK, and translates the answer back.

Differences you will see below:
  * Claude:  system prompt is a separate `system=` argument; max_tokens is required.
  * OpenAI:  Responses API; system prompt goes in `instructions=`; reply in `output_text`.
  * Gemini:  the assistant role is called "model"; text sits inside `parts`;
             settings go in a `config` object; usage is in `usage_metadata`.

The SDKs are imported only when a class is created, so the rest of the course code
(and the tests) run without them. Pass `client=` to inject a test double.
"""
import time

from .base import LLMClient, Reply, StreamResult
from .errors import translate


class ClaudeClient(LLMClient):
    provider = "claude"

    def __init__(self, model="claude-haiku-5-5", timeout=30.0, client=None):
        super().__init__(model, timeout)
        if client is None:
            import anthropic                      # pip install anthropic
            client = anthropic.Anthropic(timeout=timeout, max_retries=0)  # reads ANTHROPIC_API_KEY; we retry ourselves
        self.client = client

    def _messages(self, messages):
        return [{"role": m.role, "content": m.content} for m in messages]

    def chat(self, messages, system="", temperature=0.3, max_tokens=500):
        t0 = time.perf_counter()
        try:
            r = self.client.messages.create(model=self.model, system=system, max_tokens=max_tokens,
                                            temperature=temperature, messages=self._messages(messages))
        except Exception as e:
            raise translate(e) from e
        text = "".join(b.text for b in r.content if getattr(b, "type", "text") == "text")
        return Reply(text, r.usage.input_tokens, r.usage.output_tokens, self.model, self.provider,
                     round(time.perf_counter() - t0, 3))

    def stream(self, messages, system="", temperature=0.3, max_tokens=500, result=None):
        result = result if result is not None else StreamResult()
        result.model, result.provider = self.model, self.provider
        t0 = time.perf_counter()
        try:
            with self.client.messages.stream(model=self.model, system=system, max_tokens=max_tokens,
                                             temperature=temperature, messages=self._messages(messages)) as s:
                for piece in s.text_stream:
                    if result.first_token_seconds is None:
                        result.first_token_seconds = round(time.perf_counter() - t0, 3)
                    result.text += piece
                    yield piece
                final = s.get_final_message()
        except Exception as e:
            raise translate(e) from e
        result.input_tokens, result.output_tokens = final.usage.input_tokens, final.usage.output_tokens
        result.seconds = round(time.perf_counter() - t0, 3)


class OpenAIClient(LLMClient):
    provider = "openai"

    def __init__(self, model="gpt-6.1-terra", timeout=30.0, client=None):
        super().__init__(model, timeout)
        if client is None:
            import openai                         # pip install openai
            client = openai.OpenAI(timeout=timeout, max_retries=0)   # reads OPENAI_API_KEY
        self.client = client

    def _input(self, messages):
        return [{"role": m.role, "content": m.content} for m in messages]

    def chat(self, messages, system="", temperature=0.3, max_tokens=500):
        t0 = time.perf_counter()
        try:
            r = self.client.responses.create(model=self.model, instructions=system or None,
                                             input=self._input(messages), temperature=temperature,
                                             max_output_tokens=max_tokens)
        except Exception as e:
            raise translate(e) from e
        return Reply(r.output_text, r.usage.input_tokens, r.usage.output_tokens, self.model, self.provider,
                     round(time.perf_counter() - t0, 3))

    def stream(self, messages, system="", temperature=0.3, max_tokens=500, result=None):
        result = result if result is not None else StreamResult()
        result.model, result.provider = self.model, self.provider
        t0 = time.perf_counter()
        try:
            events = self.client.responses.create(model=self.model, instructions=system or None,
                                                  input=self._input(messages), temperature=temperature,
                                                  max_output_tokens=max_tokens, stream=True)
            for ev in events:
                if ev.type == "response.output_text.delta":
                    if result.first_token_seconds is None:
                        result.first_token_seconds = round(time.perf_counter() - t0, 3)
                    result.text += ev.delta
                    yield ev.delta
                elif ev.type == "response.completed":
                    u = ev.response.usage
                    result.input_tokens, result.output_tokens = u.input_tokens, u.output_tokens
        except Exception as e:
            raise translate(e) from e
        result.seconds = round(time.perf_counter() - t0, 3)


class GeminiClient(LLMClient):
    provider = "gemini"

    def __init__(self, model="gemini-3.1-flash-lite", timeout=30.0, client=None):
        super().__init__(model, timeout)
        if client is None:
            from google import genai              # pip install google-genai
            client = genai.Client(http_options={"timeout": int(timeout * 1000)})  # reads GEMINI_API_KEY
        self.client = client

    def _contents(self, messages):
        # Gemini calls the assistant "model", and wraps text in parts
        return [{"role": "model" if m.role == "assistant" else "user", "parts": [{"text": m.content}]}
                for m in messages]

    def _config(self, system, temperature, max_tokens):
        cfg = {"max_output_tokens": max_tokens, "temperature": temperature}
        if system:
            cfg["system_instruction"] = system
        return cfg

    def chat(self, messages, system="", temperature=0.3, max_tokens=500):
        t0 = time.perf_counter()
        try:
            r = self.client.models.generate_content(model=self.model, contents=self._contents(messages),
                                                    config=self._config(system, temperature, max_tokens))
        except Exception as e:
            raise translate(e) from e
        u = r.usage_metadata
        return Reply(r.text or "", u.prompt_token_count, u.candidates_token_count or 0, self.model, self.provider,
                     round(time.perf_counter() - t0, 3))

    def stream(self, messages, system="", temperature=0.3, max_tokens=500, result=None):
        result = result if result is not None else StreamResult()
        result.model, result.provider = self.model, self.provider
        t0 = time.perf_counter()
        try:
            for chunk in self.client.models.generate_content_stream(
                    model=self.model, contents=self._contents(messages),
                    config=self._config(system, temperature, max_tokens)):
                if chunk.text:
                    if result.first_token_seconds is None:
                        result.first_token_seconds = round(time.perf_counter() - t0, 3)
                    result.text += chunk.text
                    yield chunk.text
                if chunk.usage_metadata:
                    result.input_tokens = chunk.usage_metadata.prompt_token_count or result.input_tokens
                    result.output_tokens = chunk.usage_metadata.candidates_token_count or result.output_tokens
        except Exception as e:
            raise translate(e) from e
        result.seconds = round(time.perf_counter() - t0, 3)


# ── M4.07: native structured outputs ────────────────────────────────────────
# Each provider has its own switch for "reply with JSON that matches this schema".
# Checked 2 Dec 2026 against the providers' docs:
#   Claude:  output_config={"format": {"type": "json_schema", "schema": ...}}
#            (older code used output_format + a beta header; still accepted for now)
#   OpenAI:  Responses API text={"format": {"type": "json_schema", "name": ..., "schema": ..., "strict": True}}
#   Gemini:  config response_mime_type="application/json" + response_json_schema=...
# The schema we send comes from Pydantic: Booking.model_json_schema(), tightened by strict_schema().

def strict_schema(schema):
    """Make a Pydantic JSON schema acceptable to strict modes:
    every object lists ALL its properties as required and allows no extra keys.
    Optional fields stay optional by allowing null (Pydantic already writes anyOf [.., null]).
    'default' is removed because strict modes don't accept it."""
    import copy
    s = copy.deepcopy(schema)

    def fix(node):
        if isinstance(node, dict):
            node.pop("default", None)
            if node.get("type") == "object" and "properties" in node:
                node["required"] = list(node["properties"].keys())
                node["additionalProperties"] = False
            for v in node.values():
                fix(v)
        elif isinstance(node, list):
            for v in node:
                fix(v)
    fix(s)
    return s


def _claude_chat_json(self, messages, schema, name="result", system="", temperature=0.0, max_tokens=500):
    t0 = time.perf_counter()
    try:
        r = self.client.messages.create(model=self.model, system=system, max_tokens=max_tokens,
                                        temperature=temperature, messages=self._messages(messages),
                                        output_config={"format": {"type": "json_schema", "schema": strict_schema(schema)}})
    except Exception as e:
        raise translate(e) from e
    text = "".join(b.text for b in r.content if getattr(b, "type", "text") == "text")
    return Reply(text, r.usage.input_tokens, r.usage.output_tokens, self.model, self.provider,
                 round(time.perf_counter() - t0, 3))


def _openai_chat_json(self, messages, schema, name="result", system="", temperature=0.0, max_tokens=500):
    t0 = time.perf_counter()
    try:
        r = self.client.responses.create(model=self.model, instructions=system or None, input=self._input(messages),
                                         temperature=temperature, max_output_tokens=max_tokens,
                                         text={"format": {"type": "json_schema", "name": name,
                                                          "schema": strict_schema(schema), "strict": True}})
    except Exception as e:
        raise translate(e) from e
    return Reply(r.output_text, r.usage.input_tokens, r.usage.output_tokens, self.model, self.provider,
                 round(time.perf_counter() - t0, 3))


def _gemini_chat_json(self, messages, schema, name="result", system="", temperature=0.0, max_tokens=500):
    t0 = time.perf_counter()
    cfg = self._config(system, temperature, max_tokens)
    cfg.update({"response_mime_type": "application/json", "response_json_schema": schema})
    try:
        r = self.client.models.generate_content(model=self.model, contents=self._contents(messages), config=cfg)
    except Exception as e:
        raise translate(e) from e
    u = r.usage_metadata
    return Reply(r.text or "", u.prompt_token_count, u.candidates_token_count or 0, self.model, self.provider,
                 round(time.perf_counter() - t0, 3))


ClaudeClient.chat_json = _claude_chat_json
OpenAIClient.chat_json = _openai_chat_json
GeminiClient.chat_json = _gemini_chat_json
