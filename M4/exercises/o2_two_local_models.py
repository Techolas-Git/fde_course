"""O2 starter: run 2 open models in Ollama on the first 10 support messages and compare.

    ollama pull qwen3:4b ; ollama pull llama3.2:3b
    python3 exercises/o2_two_local_models.py qwen3:4b llama3.2:3b
Prints intent accuracy, retries, failures and median seconds for each model.
"""
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from structured_demos.intent_demo import load
from llm import LLMError, get_client
from structured import ExtractionFailed
from structured.tasks import triage

if __name__ == "__main__":
    rows = load()[:10]
    for model in sys.argv[1:] or ["qwen3:4b", "llama3.2:3b"]:
        llm = get_client("ollama", model=model)
        right = retries = fails = 0
        secs = []
        for r in rows:
            try:
                ex = triage(llm, r["text"], log=lambda *_: None)
            except (ExtractionFailed, LLMError) as e:
                fails += 1
                print(f"  {model} #{r['id']}: {e}")
                continue
            right += ex.value.intent.value == r["intent"]
            retries += ex.attempts - 1
            secs.append(sum(x.seconds for x in ex.replies))
        med = f"{statistics.median(secs):.1f} s" if secs else "-"
        print(f"{model:14} intent {right}/10 · retries {retries} · failed {fails} · median {med}")
