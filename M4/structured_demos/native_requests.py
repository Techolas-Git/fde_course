"""M4.07: what each API receives when we ask for structured output.

Uses the SDK-shaped test doubles from tests/sdk_doubles.py, so it runs with no key:
it shows the REQUEST our provider classes build. With a real key the same classes
send exactly this to Claude, OpenAI and Gemini.

    python3 structured_demos/native_requests.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
from sdk_doubles import AnthropicDouble, GeminiDouble, OpenAIDouble
from llm import Message
from llm.providers import ClaudeClient, GeminiClient, OpenAIClient, strict_schema
from structured import Triage

ANSWER = '{"intent": "order_status", "order_id": "NK-1042", "language": "en", "needs_human": false}'
msgs = [Message("user", "Where is my order NK-1042?")]
schema = Triage.model_json_schema()


def short(d):
    """Print the request part with the (long) schema replaced by a short marker."""
    def hide(x):
        if isinstance(x, dict):
            return {k: ("<Triage schema>" if k in ("schema", "response_json_schema") else hide(v)) for k, v in x.items()}
        return x
    return json.dumps(hide(d), ensure_ascii=False)


for name, cls, double in [("Claude", ClaudeClient, AnthropicDouble(text=ANSWER)),
                          ("OpenAI", OpenAIClient, OpenAIDouble(text=ANSWER)),
                          ("Gemini", GeminiClient, GeminiDouble(text=ANSWER))]:
    llm = cls(client=double)
    r = llm.chat_json(msgs, schema, name="Triage", system="Classify the message.")
    sent = double.sent
    if name == "Claude":
        part = {"output_config": sent["output_config"]}
    elif name == "OpenAI":
        part = {"text": sent["text"]}
    else:
        part = {k: sent["config"][k] for k in ("response_mime_type", "response_json_schema")}
    print(f"{name}: {short(part)}")
    print(f"   -> validated: {Triage.model_validate_json(r.text).intent.value}\n")
strict = strict_schema(schema)
print("Claude/OpenAI get the strict schema: required =", strict["required"], "· additionalProperties =", strict["additionalProperties"])
