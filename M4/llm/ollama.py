"""OllamaClient: an open model running on YOUR machine, behind the same LLMClient interface.

Ollama (ollama.com) downloads open-weight models and serves them at http://localhost:11434.
Nothing leaves your laptop and there is no bill per call. We talk to its HTTP API with
Python's built-in urllib, so there is nothing extra to pip install.

    ollama pull qwen3:4b                      # once, about 2.5 GB
    LLM_PROVIDER=ollama LLM_MODEL=qwen3:4b python3 open_models/compare_hosted_vs_local.py

API used (docs.ollama.com/api/chat, checked 2 Dec 2026):
    POST /api/chat {"model", "messages", "stream", "format", "options"}
    reply: {"message": {"role", "content"}, "prompt_eval_count", "eval_count", ...}
"""
import json
import os
import time
import urllib.error
import urllib.request

from .base import LLMClient, Reply, StreamResult
from .errors import BadRequest, LLMError, TimedOut


class OllamaClient(LLMClient):
    provider = "ollama"

    def __init__(self, model="qwen3:4b", timeout=120.0, host=None, think=None):
        super().__init__(model, timeout)   # local models on a laptop are slow: allow 2 minutes
        self.host = (host or os.getenv("OLLAMA_HOST", "http://localhost:11434")).rstrip("/")
        if think is None and os.getenv("OLLAMA_THINK"):
            think = os.getenv("OLLAMA_THINK").lower() in ("1", "true", "yes")
        self.think = think    # qwen3 "thinks" by default; OLLAMA_THINK=false makes it answer directly

    # -- plumbing ---------------------------------------------------------------
    def _post(self, path, body, stream=False):
        req = urllib.request.Request(self.host + path, data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            return urllib.request.urlopen(req, timeout=self.timeout)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")
            if e.code == 404:
                raise BadRequest(f"Ollama has no model {self.model!r}. Run: ollama pull {self.model}  ({detail})") from e
            raise LLMError(f"Ollama HTTP {e.code}: {detail}") from e
        except urllib.error.URLError as e:
            if "timed out" in str(e.reason):
                raise TimedOut(f"Ollama took longer than {self.timeout:.0f} s") from e
            raise LLMError(f"Can't reach Ollama at {self.host}. Is it running? Start it with: ollama serve") from e
        except TimeoutError as e:
            raise TimedOut(f"Ollama took longer than {self.timeout:.0f} s") from e

    def _body(self, messages, system, temperature, max_tokens, stream, fmt=None):
        msgs = ([{"role": "system", "content": system}] if system else []) + \
               [{"role": m.role, "content": m.content} for m in messages]
        body = {"model": self.model, "messages": msgs, "stream": stream,
                "options": {"temperature": temperature, "num_predict": max_tokens}}
        if fmt is not None:
            body["format"] = fmt          # "json" or a JSON schema: Ollama constrains the output to it
        if self.think is not None:
            body["think"] = self.think
        return body

    # -- the LLMClient methods ----------------------------------------------------
    def chat(self, messages, system="", temperature=0.3, max_tokens=500, fmt=None):
        t0 = time.perf_counter()
        with self._post("/api/chat", self._body(messages, system, temperature, max_tokens, False, fmt)) as r:
            data = json.loads(r.read().decode("utf-8"))
        return Reply(data["message"]["content"], data.get("prompt_eval_count", 0), data.get("eval_count", 0),
                     self.model, self.provider, round(time.perf_counter() - t0, 3))

    def chat_json(self, messages, schema, name="result", system="", temperature=0.0, max_tokens=500):
        # Ollama's docs also advise putting the schema in the prompt, to ground the model
        from .base import schema_instructions
        return self.chat(messages, system=system + schema_instructions(schema), temperature=temperature,
                         max_tokens=max_tokens, fmt=schema)

    def stream(self, messages, system="", temperature=0.3, max_tokens=500, result=None):
        result = result if result is not None else StreamResult()
        result.model, result.provider = self.model, self.provider
        t0 = time.perf_counter()
        with self._post("/api/chat", self._body(messages, system, temperature, max_tokens, True)) as r:
            for line in r:                                   # NDJSON: one JSON object per line
                if not line.strip():
                    continue
                ev = json.loads(line.decode("utf-8"))
                piece = ev.get("message", {}).get("content", "")
                if piece:
                    if result.first_token_seconds is None:
                        result.first_token_seconds = round(time.perf_counter() - t0, 3)
                    result.text += piece
                    yield piece
                if ev.get("done"):
                    result.input_tokens = ev.get("prompt_eval_count", 0)
                    result.output_tokens = ev.get("eval_count", 0)
        result.seconds = round(time.perf_counter() - t0, 3)

    def list_models(self):
        """Names of the models you have pulled (GET /api/tags)."""
        req = urllib.request.Request(self.host + "/api/tags")
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return [m["name"] for m in json.loads(r.read().decode("utf-8")).get("models", [])]
        except urllib.error.URLError as e:
            raise LLMError(f"Can't reach Ollama at {self.host}. Is it running? Start it with: ollama serve") from e
