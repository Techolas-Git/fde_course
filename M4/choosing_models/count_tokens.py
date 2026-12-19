"""Count tokens for English vs Malayalam messages with each provider's own counter.

    python3 choosing_models/count_tokens.py            # needs keys (Claude, Gemini) and `pip install tiktoken` (OpenAI)

- Claude: messages.count_tokens (free API call, exact for that model)
- Gemini: models.count_tokens (exact for that model)
- OpenAI: tiktoken's o200k_base locally (close to, not always exactly, the newest models)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PAIRS = [json.loads(l) for l in open(os.path.join(HERE, "en_ml_pairs.jsonl"), encoding="utf-8") if l.strip()]


def claude_count(text, model="claude-haiku-5-5"):
    import anthropic
    return anthropic.Anthropic().messages.count_tokens(model=model, messages=[{"role": "user", "content": text}]).input_tokens


def gemini_count(text, model="gemini-3.1-flash-lite"):
    from google import genai
    return genai.Client().models.count_tokens(model=model, contents=text).total_tokens


def openai_count(text):
    import tiktoken
    return len(tiktoken.get_encoding("o200k_base").encode(text))


if __name__ == "__main__":
    for name, fn in [("Claude", claude_count), ("Gemini", gemini_count), ("OpenAI", openai_count)]:
        try:
            en = [fn(p["en"]) for p in PAIRS]
            ml = [fn(p["ml"]) for p in PAIRS]
        except Exception as e:
            print(f"{name}: skipped ({type(e).__name__}: {e})")
            continue
        print(f"{name}: English {sum(en)} tokens, Malayalam {sum(ml)} tokens -> Malayalam = {sum(ml) / sum(en):.2f}x English")
