"""Provider-agnostic LLM client for the FDE Program (module M4; M4.07–M4.08 added
chat_json for structured outputs, an Ollama provider for open models, and a replay provider).

    from llm import get_client, Message
    llm = get_client()                      # reads LLM_PROVIDER and LLM_MODEL
    reply = llm.chat([Message("user", "Hi")], system="Be brief.")
"""
import os

from .base import LLMClient, Message, Reply, StreamResult
from .errors import BadRequest, LLMError, Overloaded, RateLimited, TimedOut
from .retry import backoff_delays, with_retries

DEFAULT_MODELS = {
    "claude": "claude-haiku-5-5",
    "openai": "gpt-6.1-terra",
    "gemini": "gemini-3.1-flash-lite",
    "ollama": "qwen3:4b",          # M4.08: an open model on your own machine
    "fake": "fake-model",
    "replay": "hosted",           # M4.06 onward: recorded SAMPLE replies (not real model output)
}


def get_client(provider=None, model=None, timeout=None, **kw) -> LLMClient:
    """The ONE place that knows which provider classes exist."""
    env_provider = os.getenv("LLM_PROVIDER")
    provider = (provider or env_provider or "fake").lower()
    if provider not in DEFAULT_MODELS:
        raise ValueError(f"Unknown LLM_PROVIDER {provider!r}. Use claude, openai, gemini, ollama, replay or fake.")
    # LLM_MODEL belongs to LLM_PROVIDER. Scripts that loop over providers (the lab, the evals, one_prompt_all)
    # get each other provider's default, so LLM_MODEL=claude-haiku-5-5 is never sent to OpenAI or Gemini.
    # With no LLM_PROVIDER set, LLM_MODEL goes to the provider the script chose (e.g. LLM_MODEL=local for replay).
    use_env_model = env_provider is None or provider == env_provider.lower()
    model = model or (os.getenv("LLM_MODEL") if use_env_model else None) or DEFAULT_MODELS[provider]
    if provider == "claude":
        from .providers import ClaudeClient as C
    elif provider == "openai":
        from .providers import OpenAIClient as C
    elif provider == "gemini":
        from .providers import GeminiClient as C
    elif provider == "ollama":
        from .ollama import OllamaClient as C
        if not timeout and not os.getenv("LLM_TIMEOUT"):
            timeout = 120          # local models are slower: allow 2 minutes
    elif provider == "replay":
        from .replay import ReplayClient as C
    elif provider == "fake":
        from .fake import FakeClient as C
    else:
        raise ValueError(f"Unknown LLM_PROVIDER {provider!r}. Use claude, openai, gemini, ollama, replay or fake.")
    timeout = float(timeout or os.getenv("LLM_TIMEOUT", "30"))
    return C(model=model, timeout=timeout, **kw)


__all__ = ["get_client", "Message", "Reply", "StreamResult", "LLMClient", "with_retries", "backoff_delays",
           "LLMError", "RateLimited", "TimedOut", "Overloaded", "BadRequest", "DEFAULT_MODELS"]
