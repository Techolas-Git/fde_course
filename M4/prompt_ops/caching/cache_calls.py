"""Turn on prompt caching in each API and read the usage numbers.

    python3 prompt_ops/caching/cache_calls.py --provider fake      # offline simulator, no key
    python3 prompt_ops/caching/cache_calls.py --provider claude    # needs ANTHROPIC_API_KEY
    python3 prompt_ops/caching/cache_calls.py --provider openai    # needs OPENAI_API_KEY
    python3 prompt_ops/caching/cache_calls.py --provider gemini    # needs GEMINI_API_KEY

Sends 3 different questions with the SAME long stable prompt, 2 seconds apart.
Expect call 1 to WRITE (or be uncached on Gemini) and calls 2-3 to READ.
"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from llm import Message
from llm.caching import (CacheSimulator, claude_cached, cost_inr_cached, gemini_cached, openai_cached)
from nila_kart_prompt import stable_prompt

QUESTIONS = ["Do you ship to Dubai?", "Is the jackfruit chips pack 200 g?", "Nalla pepper undo? Wayanad?"]
MODELS = {"claude": "claude-haiku-5-5", "openai": "gpt-6.1-terra", "gemini": "gemini-2.5-flash", "fake": "claude-haiku-5-5"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="fake", choices=MODELS)
    a = ap.parse_args()
    model, stable = MODELS[a.provider], stable_prompt()
    if a.provider == "claude":
        import anthropic; client = anthropic.Anthropic(); fn = claude_cached
    elif a.provider == "openai":
        import openai; client = openai.OpenAI(); fn = openai_cached
    elif a.provider == "gemini":
        from google import genai; client = genai.Client(); fn = gemini_cached
    else:
        sim = CacheSimulator(model)
        def fn(_c, _m, s, msgs, **k):
            return "(simulated)", sim.call([s, msgs[-1].content], 1, output_tokens=40)
        client = None
    print(f"provider={a.provider} model={model}")
    for q in QUESTIONS:
        t0 = time.perf_counter()
        text, u = fn(client, model, stable, [Message("user", q)])
        secs = time.perf_counter() - t0
        print(f"{q[:34]:36} uncached={u.uncached:<5} write={u.cache_write:<5} read={u.cache_read:<5} "
              f"₹{cost_inr_cached(model, u):.5f}  {secs:.2f}s")
        time.sleep(2 if a.provider != "fake" else 0)


if __name__ == "__main__":
    main()
