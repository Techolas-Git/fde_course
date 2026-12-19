# F2.09 · your first LLM API call. Needs GEMINI_API_KEY in .env (backend only, never the frontend).
# Get a free key in Google AI Studio (aistudio.google.com) with your personal Gmail. No billing needed.
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()         # reads GEMINI_API_KEY from the environment

resp = client.models.generate_content(
    model=os.getenv("LLM_MODEL", "gemini-flash-latest"),
    contents="What can I cook with rice, coconut and curry leaves?",
    config=types.GenerateContentConfig(
        system_instruction="You are a friendly cooking assistant for students in Kerala. Answer in 2 sentences.",
        max_output_tokens=400,  # the reply can't be longer than this: a length (and cost) cap
        temperature=0.2,        # low = more predictable, high = more varied (some newer models ignore it)
        thinking_config=types.ThinkingConfig(thinking_level="low"),  # less hidden "thinking": faster, fewer tokens
    ),
)

u = resp.usage_metadata
print(resp.text)
print("input tokens:   ", u.prompt_token_count)
print("output tokens:  ", u.candidates_token_count)
print("thinking tokens:", u.thoughts_token_count or 0)
print("finish reason:  ", resp.candidates[0].finish_reason)
