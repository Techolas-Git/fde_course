# F2.09 · same question, two system prompts. Notice how much the system prompt changes the reply.
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()         # reads GEMINI_API_KEY from the environment
QUESTION = "I have eggs, onion and bread. What should I make for dinner?"

SYSTEMS = {
    "chef": "You are a cheerful home chef. Suggest one dish in 2 sentences.",
    "nutritionist": "You are a careful nutritionist. Reply in 3 bullet points: dish, protein estimate, one tip.",
}

for label, system in SYSTEMS.items():
    resp = client.models.generate_content(
        model=os.getenv("LLM_MODEL", "gemini-flash-latest"),
        contents=QUESTION,
        config=types.GenerateContentConfig(
            system_instruction=system, max_output_tokens=400, temperature=0.2,
            thinking_config=types.ThinkingConfig(thinking_level="low")))
    print(f"--- {label} ({resp.usage_metadata.candidates_token_count} output tokens)")
    print(resp.text)
