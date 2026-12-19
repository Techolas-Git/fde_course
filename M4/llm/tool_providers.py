"""One `turn()` per provider: send the neutral transcript + tools, get back a ModelTurn.

The neutral transcript (llm/tools.py) has three kinds of item: Text, AskTools and
ToolResults. Each class below translates it into its provider's message format.
Text content may be a plain string or a list of PARTS for multimodal input:
    {"type": "text", "text": "..."}
    {"type": "image", "media_type": "image/jpeg", "data": "<base64>"}
    {"type": "pdf", "data": "<base64>", "filename": "menu.pdf"}

SDKs are imported only when a class is created without `client=`, so tests and
offline runs need no SDK. Pass `client=` to use a test double.
"""
import json
import time

from .errors import translate
from .tools import AskTools, ModelTurn, Text, ToolCall, ToolResults


# ─────────────────────────────── Claude (Messages API) ───────────────────────────────
class ClaudeTools:
    provider = "claude"

    def __init__(self, model="claude-haiku-5-5", timeout=30.0, client=None):
        if client is None:
            import anthropic
            client = anthropic.Anthropic(timeout=timeout, max_retries=0)
        self.client, self.model = client, model

    @staticmethod
    def _parts(content):
        if isinstance(content, str):
            return content
        out = []
        for p in content:
            if p["type"] == "text":
                out.append({"type": "text", "text": p["text"]})
            elif p["type"] == "image":
                out.append({"type": "image", "source": {"type": "base64", "media_type": p["media_type"], "data": p["data"]}})
            elif p["type"] == "pdf":
                out.append({"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": p["data"]}})
        return out

    def _messages(self, transcript):
        msgs = []
        for item in transcript:
            if isinstance(item, Text):
                msgs.append({"role": item.role, "content": self._parts(item.content)})
            elif isinstance(item, AskTools):
                blocks = [{"type": "text", "text": item.text}] if item.text else []
                blocks += [{"type": "tool_use", "id": c.id, "name": c.name, "input": c.args} for c in item.calls]
                msgs.append({"role": "assistant", "content": blocks})
            elif isinstance(item, ToolResults):
                msgs.append({"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": r.id, "content": r.content, "is_error": r.is_error}
                    for r in item.results]})
        return msgs

    def turn(self, transcript, tools=(), system="", max_tokens=800, temperature=0.0):
        t0 = time.perf_counter()
        kw = dict(model=self.model, max_tokens=max_tokens, temperature=temperature,
                  system=system, messages=self._messages(transcript))
        if tools:
            kw["tools"] = [t.for_claude() for t in tools]
        try:
            r = self.client.messages.create(**kw)
        except Exception as e:
            raise translate(e) from e
        text = "".join(b.text for b in r.content if b.type == "text")
        calls = [ToolCall(b.id, b.name, dict(b.input)) for b in r.content if b.type == "tool_use"]
        return ModelTurn(text, calls, r.usage.input_tokens, r.usage.output_tokens, self.model, self.provider)


# ─────────────────────────────── OpenAI (Responses API) ───────────────────────────────
class OpenAITools:
    provider = "openai"

    def __init__(self, model="gpt-6.1-terra", timeout=30.0, client=None):
        if client is None:
            import openai
            client = openai.OpenAI(timeout=timeout, max_retries=0)
        self.client, self.model = client, model

    @staticmethod
    def _parts(content):
        if isinstance(content, str):
            return content
        out = []
        for p in content:
            if p["type"] == "text":
                out.append({"type": "input_text", "text": p["text"]})
            elif p["type"] == "image":
                out.append({"type": "input_image", "image_url": f"data:{p['media_type']};base64,{p['data']}"})
            elif p["type"] == "pdf":
                out.append({"type": "input_file", "filename": p.get("filename", "file.pdf"),
                            "file_data": f"data:application/pdf;base64,{p['data']}"})
        return out

    def _input(self, transcript):
        items = []
        for item in transcript:
            if isinstance(item, Text):
                items.append({"role": item.role, "content": self._parts(item.content)})
            elif isinstance(item, AskTools):
                if item.text:
                    items.append({"role": "assistant", "content": item.text})
                items += [{"type": "function_call", "call_id": c.id, "name": c.name,
                           "arguments": json.dumps(c.args, ensure_ascii=False)} for c in item.calls]
            elif isinstance(item, ToolResults):
                items += [{"type": "function_call_output", "call_id": r.id, "output": r.content} for r in item.results]
        return items

    def turn(self, transcript, tools=(), system="", max_tokens=800, temperature=0.0):
        kw = dict(model=self.model, instructions=system or None, input=self._input(transcript),
                  max_output_tokens=max_tokens, temperature=temperature)
        if tools:
            kw["tools"] = [t.for_openai() for t in tools]
        try:
            r = self.client.responses.create(**kw)
        except Exception as e:
            raise translate(e) from e
        calls = [ToolCall(o.call_id, o.name, json.loads(o.arguments or "{}"))
                 for o in r.output if o.type == "function_call"]
        return ModelTurn(r.output_text or "", calls, r.usage.input_tokens, r.usage.output_tokens, self.model, self.provider)


# ─────────────────────────────── Gemini (google-genai) ───────────────────────────────
class GeminiTools:
    provider = "gemini"

    def __init__(self, model="gemini-3.1-flash-lite", timeout=30.0, client=None):
        if client is None:
            from google import genai
            client = genai.Client(http_options={"timeout": int(timeout * 1000)})
        self.client, self.model = client, model

    @staticmethod
    def _parts(content):
        if isinstance(content, str):
            return [{"text": content}]
        out = []
        for p in content:
            if p["type"] == "text":
                out.append({"text": p["text"]})
            elif p["type"] == "image":
                out.append({"inline_data": {"mime_type": p["media_type"], "data": p["data"]}})
            elif p["type"] == "pdf":
                out.append({"inline_data": {"mime_type": "application/pdf", "data": p["data"]}})
        return out

    def _contents(self, transcript):
        contents = []
        for item in transcript:
            if isinstance(item, Text):
                contents.append({"role": "model" if item.role == "assistant" else "user", "parts": self._parts(item.content)})
            elif isinstance(item, AskTools):
                parts = [{"text": item.text}] if item.text else []
                parts += [{"function_call": {"id": c.id, "name": c.name, "args": c.args}} for c in item.calls]
                contents.append({"role": "model", "parts": parts})
            elif isinstance(item, ToolResults):
                contents.append({"role": "user", "parts": [
                    {"function_response": {"id": r.id, "name": r.name,
                                           "response": {"error" if r.is_error else "result": r.content}}}
                    for r in item.results]})
        return contents

    def turn(self, transcript, tools=(), system="", max_tokens=800, temperature=0.0):
        cfg = {"max_output_tokens": max_tokens, "temperature": temperature}
        if system:
            cfg["system_instruction"] = system
        if tools:
            cfg["tools"] = [{"function_declarations": [t.for_gemini() for t in tools]}]
        try:
            r = self.client.models.generate_content(model=self.model, contents=self._contents(transcript), config=cfg)
        except Exception as e:
            raise translate(e) from e
        calls = [ToolCall(fc.id or f"call_{i}", fc.name, dict(fc.args or {}))
                 for i, fc in enumerate(r.function_calls or [])]
        u = r.usage_metadata
        text = "" if calls else (r.text or "")
        return ModelTurn(text, calls, u.prompt_token_count, u.candidates_token_count or 0, self.model, self.provider)


def get_tool_model(provider, model=None, **kw):
    """LLM_PROVIDER-style switch for tool-capable models. 'scripted' = offline stand-in."""
    provider = provider.lower()
    if provider == "claude":
        return ClaudeTools(model or "claude-haiku-5-5", **kw)
    if provider == "openai":
        return OpenAITools(model or "gpt-6.1-terra", **kw)
    if provider == "gemini":
        return GeminiTools(model or "gemini-3.1-flash-lite", **kw)
    raise ValueError(f"unknown provider {provider!r}")
