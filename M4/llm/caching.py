"""Prompt caching for the three APIs, plus an offline cache simulator.

Prompt caching = the provider remembers the work it did on the START of your prompt
(the "prefix"). If the next request starts with exactly the same tokens, that part
is charged at a small fraction of the normal input price and the answer starts sooner.

Only an identical prefix counts. One changed character early in the prompt and
everything after it is new again. So: stable instructions FIRST, the changing
message LAST.

RULES AND PRICES CHANGE. The Claude and OpenAI rows of CACHE_RULES were re-checked on 15 Dec 2026
(the Gemini rows on 2 Dec 2026) on the providers' own docs. Check again before you quote a client.
  Claude:  platform.claude.com/docs/en/build-with-claude/prompt-caching
  OpenAI:  developers.openai.com/api/docs/guides/prompt-caching
  Gemini:  ai.google.dev/gemini-api/docs/caching and /pricing
"""
import hashlib
import time
from dataclasses import dataclass

from .pricing import PRICES, USD_TO_INR

CACHE_CHECKED = "15 Dec 2026"

# model: (write multiplier, read multiplier, minimum cacheable tokens, how you turn it on)
# Multipliers are on the model's normal input price.
CACHE_RULES = {
    "claude-haiku-5-5":  (1.25, 0.10, 512, "cache_control (top level or on a block); 5-min TTL, 1h at 2x"),
    "claude-sonnet-5-5": (1.25, 0.05, 512, "cache_control (top level or on a block); 5-min TTL, 1h at 2x"),
    "claude-opus-5-5":   (1.25, 0.05, 512, "cache_control (top level or on a block); 5-min TTL, 1h at 2x"),
    "gpt-6-luna":        (1.25, 0.10, 1024, "automatic; 30-min TTL (12h option at 2.5x write)"),
    "gpt-6.1-terra":     (1.25, 0.05, 1024, "automatic; 30-min TTL (12h option at 2.5x write)"),
    "gpt-6.1-sol":       (1.25, 0.05, 1024, "automatic; 30-min TTL (12h option at 2.5x write)"),
    # Gemini implicit caching: no write surcharge (first time is normal input); reads 0.1x.
    # 2.5 Flash minimum is 2,048. 3.1 Flash-Lite and 3.5 Flash minimums are not listed on the
    # docs page (2 Dec 2026); other Gemini 3.x Flash models need 4,096, so we assume 4,096.
    "gemini-3.1-flash-lite": (1.00, 0.10, 4096, "implicit (automatic, no guarantee); explicit caches cost storage"),
    "gemini-2.5-flash":      (1.00, 0.10, 2048, "implicit (automatic, no guarantee); explicit caches cost storage"),
    "gemini-3.5-flash":      (1.00, 0.10, 4096, "implicit (automatic, no guarantee); explicit caches cost storage"),
}


@dataclass
class CacheUsage:
    uncached: int      # input tokens charged at the normal price
    cache_write: int   # input tokens written to the cache this call
    cache_read: int    # input tokens read from the cache this call
    output: int

    @property
    def total_input(self):
        return self.uncached + self.cache_write + self.cache_read


def cost_inr_cached(model, u: CacheUsage, rate=USD_TO_INR):
    """Rupee cost of one call, with cache writes and reads priced separately."""
    pin, pout = PRICES[model]
    wmul, rmul, _, _ = CACHE_RULES[model]
    usd = (u.uncached * pin + u.cache_write * pin * wmul + u.cache_read * pin * rmul + u.output * pout) / 1_000_000
    return usd * rate


# ---------------------------------------------------------------------------
# Real calls (need the SDKs and an API key). Each returns (text, CacheUsage).
# `stable` = the long part that never changes (policy, catalogue, examples).
# `messages` = the conversation, with the newest user message last.
# ---------------------------------------------------------------------------
def claude_cached(client, model, stable, messages, max_tokens=300):
    r = client.messages.create(
        model=model, max_tokens=max_tokens,
        system=[{"type": "text", "text": stable, "cache_control": {"type": "ephemeral"}}],  # breakpoint after the policy
        messages=[{"role": m.role, "content": m.content} for m in messages])
    u = r.usage
    text = "".join(b.text for b in r.content if getattr(b, "type", "text") == "text")
    return text, CacheUsage(u.input_tokens, u.cache_creation_input_tokens or 0, u.cache_read_input_tokens or 0,
                            u.output_tokens)


def openai_cached(client, model, stable, messages, max_tokens=300, cache_key="nila-kart-support"):
    # Automatic: just keep `instructions` identical and FIRST. prompt_cache_key keeps
    # one customer's cache accounting separate from another's.
    r = client.responses.create(model=model, instructions=stable, max_output_tokens=max_tokens,
                                input=[{"role": m.role, "content": m.content} for m in messages],
                                prompt_cache_key=cache_key)
    u = r.usage
    d = getattr(u, "input_tokens_details", None)
    read = getattr(d, "cached_tokens", 0) or 0
    write = getattr(d, "cache_write_tokens", 0) or 0
    return r.output_text, CacheUsage(u.input_tokens - read - write, write, read, u.output_tokens)


def gemini_cached(client, model, stable, messages, max_tokens=300):
    # Implicit: put the big stable part first (system_instruction), the question last.
    r = client.models.generate_content(
        model=model,
        contents=[{"role": "model" if m.role == "assistant" else "user", "parts": [{"text": m.content}]}
                  for m in messages],
        config={"system_instruction": stable, "max_output_tokens": max_tokens})
    u = r.usage_metadata
    read = getattr(u, "cached_content_token_count", 0) or 0
    return r.text or "", CacheUsage(u.prompt_token_count - read, 0, read, u.candidates_token_count or 0)


# ---------------------------------------------------------------------------
# Offline simulator: behaves like a provider's prefix cache, so you can SEE why
# order matters without an API key. It is a teaching model, not a real provider.
# ---------------------------------------------------------------------------
def rough_tokens(text):
    from .fake import rough_tokens as rt
    return rt(text)


class CacheSimulator:
    """A prompt is a list of blocks. The cache breakpoint is after block `cut`
    (like Claude's cache_control). If that whole prefix was seen within the TTL,
    it is a READ; otherwise, if it's long enough, it is a WRITE."""

    def __init__(self, model="claude-haiku-5-5", ttl_seconds=300, clock=time.monotonic):
        self.model, self.ttl, self.clock = model, ttl_seconds, clock
        self.store = {}            # prefix hash -> expiry time
        self.min_tokens = CACHE_RULES[model][2]

    def call(self, blocks, cut, output_tokens=80):
        prefix = "".join(blocks[:cut])
        rest = "".join(blocks[cut:])
        ptoks, rtoks = rough_tokens(prefix), (rough_tokens(rest) if rest else 0)
        key = hashlib.sha256(prefix.encode()).hexdigest()
        now = self.clock()
        if self.store.get(key, 0) > now:                 # hit: read, and the TTL refreshes
            self.store[key] = now + self.ttl
            return CacheUsage(rtoks, 0, ptoks, output_tokens)
        if ptoks >= self.min_tokens:                     # miss but big enough: write
            self.store[key] = now + self.ttl
            return CacheUsage(rtoks, ptoks, 0, output_tokens)
        return CacheUsage(ptoks + rtoks, 0, 0, output_tokens)   # too short to cache
