"""M4.08: is Ollama running, which models do you have, and does our LLMClient talk to it?

    ollama serve            # usually already running after install
    ollama pull qwen3:4b
    python3 open_models/ollama_check.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import LLMError, Message, get_client

llm = get_client("ollama", model=os.getenv("LLM_MODEL", "qwen3:4b"))
try:
    print("Ollama at", llm.host, "· models pulled:", ", ".join(llm.list_models()) or "none")
    r = llm.chat([Message("user", "Say namaskaram in one word.")], max_tokens=20)
    print(f"{r.model} replied: {r.text!r} · {r.input_tokens} in / {r.output_tokens} out tokens · {r.seconds:.2f} s")
    print("Streaming:", end=" ")
    for piece in llm.stream([Message("user", "Say hello")]):
        print(piece, end="|", flush=True)
    print()
except LLMError as e:
    print("Problem:", e)
