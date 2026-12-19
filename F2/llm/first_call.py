# F2.09 · your first LLM API call. Needs ANTHROPIC_API_KEY in .env (backend only, never the frontend).
import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()            # reads ANTHROPIC_API_KEY from the environment

resp = client.messages.create(
    model=os.getenv("LLM_MODEL", "claude-haiku-5-5"),
    max_tokens=200,             # the reply can't be longer than this: a cost cap
    temperature=0.2,            # low = more predictable, high = more varied
    system="You are a friendly cooking assistant for students in Kerala. Answer in 2 sentences.",
    messages=[{"role": "user", "content": "What can I cook with rice, coconut and curry leaves?"}],
)

print(resp.content[0].text)
print("input tokens: ", resp.usage.input_tokens)
print("output tokens:", resp.usage.output_tokens)
print("stop reason:  ", resp.stop_reason)
