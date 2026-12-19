"""One prompt through every provider via our LLMClient, with tokens, ₹ cost and time.

    python3 apis/one_prompt_all.py            # providers whose key is set
    python3 apis/one_prompt_all.py --fake     # offline practice
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import Message, get_client, LLMError
from llm.pricing import cost_inr, rupees

SYSTEM = "You are a helpful support assistant for Nila Kart, an online store in Kochi. Answer in 2 sentences."
QUESTION = "How long does delivery to Thrissur take?"
KEYS = {"claude": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY", "gemini": "GEMINI_API_KEY"}

providers = ["fake"] if "--fake" in sys.argv else [p for p, k in KEYS.items() if os.getenv(k)]
if not providers:
    sys.exit("No API keys found. Add one to .env, or run with --fake to practise offline.")

print(f"{'provider':9}{'model':24}{'in':>5}{'out':>5}{'cost':>11}{'secs':>6}")
for p in providers:
    llm = get_client(p)
    try:
        r = llm.chat([Message("user", QUESTION)], system=SYSTEM, max_tokens=200)
    except LLMError as e:
        print(f"{p:9}failed: {type(e).__name__}: {e}")
        continue
    print(f"{p:9}{r.model:24}{r.input_tokens:>5}{r.output_tokens:>5}"
          f"{rupees(cost_inr(r.model, r.input_tokens, r.output_tokens)):>11}{r.seconds:>6.2f}")
    print(f"         -> {r.text}")
