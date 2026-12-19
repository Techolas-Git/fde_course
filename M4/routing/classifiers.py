"""Real classifiers for router_lab.py --real: a local model through Ollama and a hosted model.

Each returns (label, confidence, input_tokens, output_tokens). The model is asked for JSON
with its own confidence. Models are often over-confident, so CHECK the threshold on your
eval set; don't trust the number blindly.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import Message, get_client
from llm.ollama import OllamaClient

PROMPT = """Classify the Nila Kart customer message into exactly one intent:
order_status, return, complaint, other. Messages may be English or Manglish.
Reply with JSON only: {"intent": "...", "confidence": 0.0-1.0}"""
LABELS = {"order_status", "return", "complaint", "other"}


def _parse(text):
    try:
        d = json.loads(text[text.index("{"): text.rindex("}") + 1])
        label = d.get("intent") if d.get("intent") in LABELS else "other"
        return label, float(d.get("confidence", 0.0))
    except (ValueError, TypeError):
        return "other", 0.0                       # unreadable -> not sure -> the cascade escalates


class LocalClassifier:
    def __init__(self, model=os.getenv("LOCAL_MODEL", "llama3.2:3b")):
        self.llm, self.name = OllamaClient(model, timeout=20), f"local {model}"

    def classify(self, text):
        r = self.llm.chat([Message("user", text)], system=PROMPT, temperature=0, max_tokens=40, json_format=True)
        return (*_parse(r.text), r.input_tokens, r.output_tokens)


class HostedClassifier:
    def __init__(self, provider=os.getenv("HOSTED_PROVIDER", "claude"), timeout=10):
        self.llm = get_client(provider, timeout=timeout)
        self.name = f"hosted {self.llm.model}"

    def classify(self, text):
        r = self.llm.chat([Message("user", text)], system=PROMPT, temperature=0, max_tokens=40)
        return (*_parse(r.text), r.input_tokens, r.output_tokens)
