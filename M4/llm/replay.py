"""ReplayClient: plays back RECORDED replies, so the course scripts run with no key and no internet.

IMPORTANT: the files in recordings/ are SAMPLE replies written by the course team
(tools/make_sample_recordings.py). They are NOT real model output. They exist so you
can run the scoring, validation and retry code today. Run the same script with a real
provider (LLM_PROVIDER=claude / openai / gemini / ollama) to get your own numbers.

A recording is found by a hash of (recording set, system prompt, the messages sent).
If the prompt changes, the hash changes and you get a clear "no recording" error.
"""
import hashlib
import json
import os
import time

from .base import LLMClient, Reply, StreamResult
from .errors import LLMError

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recordings")


def key_for(system, messages):
    raw = system + "\n␞\n" + "\n␞\n".join(f"{m.role}:{m.content}" for m in messages)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


class ReplayClient(LLMClient):
    provider = "replay"

    def __init__(self, model="hosted", timeout=30.0, root=ROOT):
        """model names the recording set: 'hosted' (stands in for claude-haiku-5-5) or 'local' (qwen3:4b)."""
        super().__init__(model, timeout)
        self.table = {}
        path = os.path.join(root, f"{model}.jsonl")
        if not os.path.exists(path):
            raise LLMError(f"No recording set {path}. Sets: hosted, local.")
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    row = json.loads(line)
                    self.table[row["key"]] = row

    def _find(self, messages, system):
        k = key_for(system, messages)
        if k not in self.table:
            raise LLMError(f"No recorded reply for this prompt (key {k}). Did you edit the prompt? "
                           f"Recordings only cover the course prompts; use a real provider for your own.")
        return self.table[k]

    def chat(self, messages, system="", temperature=0.3, max_tokens=500):
        row = self._find(messages, system)
        return Reply(row["text"], row["input_tokens"], row["output_tokens"], row["as_model"], self.provider,
                     row.get("seconds", 0.0))

    def chat_json(self, messages, schema, name="result", system="", temperature=0.0, max_tokens=500):
        return self.chat(messages, system=system, temperature=temperature, max_tokens=max_tokens)

    def stream(self, messages, system="", temperature=0.3, max_tokens=500, result=None):
        result = result if result is not None else StreamResult()
        r = self.chat(messages, system)
        result.model, result.provider = r.model, r.provider
        result.text, result.input_tokens, result.output_tokens = r.text, r.input_tokens, r.output_tokens
        result.first_token_seconds = result.seconds = r.seconds
        yield r.text
