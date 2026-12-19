# F2.09 · same question, two system prompts. Notice how much the system prompt changes the reply.
import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()
QUESTION = "I have eggs, onion and bread. What should I make for dinner?"

SYSTEMS = {
    "chef": "You are a cheerful home chef. Suggest one dish in 2 sentences.",
    "nutritionist": "You are a careful nutritionist. Reply in 3 bullet points: dish, protein estimate, one tip.",
}

for label, system in SYSTEMS.items():
    resp = client.messages.create(
        model=os.getenv("LLM_MODEL", "claude-haiku-5-5"), max_tokens=200, temperature=0.2,
        system=system, messages=[{"role": "user", "content": QUESTION}])
    print(f"--- {label} ({resp.usage.output_tokens} output tokens)")
    print(resp.content[0].text)
