"""The SAME task with each provider's official SDK, written out in full so you can
compare them side by side. Needs real keys in your .env:
ANTHROPIC_API_KEY, OPENAI_API_KEY, GEMINI_API_KEY.  Run:  python3 apis/raw_calls.py
"""
SYSTEM = "You are a helpful support assistant for Nila Kart, an online store in Kochi. Answer in 2 sentences."
QUESTION = "How long does delivery to Thrissur take?"


def claude():
    import anthropic
    client = anthropic.Anthropic()                      # reads ANTHROPIC_API_KEY
    r = client.messages.create(
        model="claude-haiku-5-5",
        system=SYSTEM,                                  # system prompt: its own argument
        max_tokens=200,                                 # required
        temperature=0.3,
        messages=[{"role": "user", "content": QUESTION}],
    )
    return r.content[0].text, r.usage.input_tokens, r.usage.output_tokens


def gpt():
    from openai import OpenAI
    client = OpenAI()                                   # reads OPENAI_API_KEY
    r = client.responses.create(
        model="gpt-6.1-terra",
        instructions=SYSTEM,                            # system prompt: "instructions"
        input=[{"role": "user", "content": QUESTION}],
        max_output_tokens=200,
        temperature=0.3,
    )
    return r.output_text, r.usage.input_tokens, r.usage.output_tokens


def gemini():
    from google import genai
    client = genai.Client()                             # reads GEMINI_API_KEY
    r = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=[{"role": "user", "parts": [{"text": QUESTION}]}],
        config={"system_instruction": SYSTEM, "max_output_tokens": 200, "temperature": 0.3},
    )
    u = r.usage_metadata
    return r.text, u.prompt_token_count, u.candidates_token_count


if __name__ == "__main__":
    for name, fn in [("Claude", claude), ("GPT", gpt), ("Gemini", gemini)]:
        try:
            text, tin, tout = fn()
            print(f"{name:7} in={tin:<4} out={tout:<4} {text}")
        except Exception as e:                           # a missing key should not stop the others
            print(f"{name:7} skipped: {type(e).__name__}: {e}")
