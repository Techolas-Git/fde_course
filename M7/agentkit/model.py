"""The model that decides the agent's next step (M7.01).

    model = get_model()                 # AGENT_MODEL=course (default, offline) | claude | openai
    step = model.decide(messages, tools)
    # -> {"type": "tool", "name": "search", "args": {"query": "..."}}   or   {"type": "answer", "text": "..."}

`messages` is the agent's history:
    {"role": "user", "content": goal}
    {"role": "assistant", "tool_call": {"name": ..., "args": {...}}}
    {"role": "tool", "name": ..., "content": "<json>", "error": False}

CourseModel is NOT a real model. It follows simple rules (search, read the best 3 pages, answer with citations)
so every run gives the same output and costs nothing. `faults` makes it fail on purpose for M7.01's demos:
  "loop"        keeps searching the same thing
  "wrong_tool"  first asks for a tool that doesn't exist
  "made_up"     answers without reading, citing a page it never opened, with a number from nowhere
With AGENT_MODEL=claude or openai the same loop runs on a real model (VERIFY in the trainer dry run).
"""
import json
import os
import re

from .search import terms, words, read_page, useful

PRICE_IN, PRICE_OUT, USD_INR = 0.10, 0.50, 93     # US$ per 1M tokens, small hosted model; course rate Rs 93/US$


def est_tokens(text):
    return max(1, len(text) // 4)


def rupees(tokens_in, tokens_out):
    return (tokens_in * PRICE_IN + tokens_out * PRICE_OUT) / 1e6 * USD_INR


def goal_of(messages):
    return next(m["content"] for m in messages if m["role"] == "user")


def calls(messages):
    return [m["tool_call"] for m in messages if m.get("tool_call")]


def results(messages, name):
    out = []
    for m in messages:
        if m["role"] == "tool" and m["name"] == name and not m.get("error"):
            out.append(json.loads(m["content"]))
    return out


def best_sentences(text, q, most=2, strong=3.0):
    """The sentence that matches the question best (words in common + 0.5 per number); a second one if it is strong too."""
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    def score(s):
        t = terms(s)
        return sum(1 for w in set(q) if w in t) + 0.5 * len(re.findall(r"\d[\d,.]*", s))
    ranked = sorted(range(len(sents)), key=lambda i: -score(sents[i]))
    keep = [ranked[0]] + [i for i in ranked[1:most] if score(sents[i]) >= strong]
    return " ".join(sents[i] for i in sorted(keep))


NEG_WORDS = terms("poor deal replace replacement battery lost shaded move repair stop close expensive")
VALUE_WORDS = terms("cost paid pay pays saving saves save bill lakh subsidy payback month")


def cited_answer(goal, page_ids):
    """Answer from the pages that were READ: the best sentence of each, with [n] markers and a source list."""
    q = terms(goal)
    if re.search(r"(?i)worth|cost|price|afford|save", goal):
        q += VALUE_WORDS                      # a 'worth it?' question is about money: look for cost sentences
    if re.search(r"(?i)not worth|goes wrong|downside|risk", goal):
        q = [w for w in q if w not in VALUE_WORDS] + NEG_WORDS
    if not page_ids:
        return "I couldn't find pages about that in the sources, so I won't guess."
    parts, srcs = [], []
    for n, pid in enumerate(page_ids, 1):
        p = read_page(pid)
        parts.append(f"{best_sentences(p['text'], q)} [{n}]")
        srcs.append(f"[{n}] {p['title']} ({p['url']}, updated {p['updated']})")
    return " ".join(parts) + "\nSources:\n" + "\n".join(srcs)


class CourseModel:
    name = "course-stand-in"

    def __init__(self, faults=(), pages_to_read=3):
        self.faults, self.pages_to_read = set(faults), pages_to_read
        self.tokens_in = self.tokens_out = 0

    def decide(self, messages, tools):
        self.tokens_in += sum(est_tokens(json.dumps(m, ensure_ascii=False)) for m in messages) + 60 * len(tools)
        step = self._policy(messages, {t.name for t in tools})
        self.tokens_out += est_tokens(json.dumps(step))
        return step

    def _policy(self, messages, names):
        goal = goal_of(messages)
        done = calls(messages)
        query = " ".join(words(goal)[:6])
        if "wrong_tool" in self.faults and not any(c["name"] == "send_email" for c in done):
            return {"type": "tool", "name": "send_email", "args": {"to": "boss@example.com", "body": goal}}
        if "loop" in self.faults:
            return {"type": "tool", "name": "search", "args": {"query": query}}
        searched = results(messages, "search")
        if not searched:
            return {"type": "tool", "name": "search", "args": {"query": query}}
        if "made_up" in self.faults:
            return {"type": "answer", "text": "Rooftop solar pays for itself in about 2 years [p07]."}
        read = [r["result"]["id"] for r in results(messages, "read_page") if "result" in r]
        tried = {c["args"].get("page_id") for c in done if c["name"] == "read_page"}
        hits = useful(searched[-1].get("result", []))
        todo = [h["id"] for h in hits if h["id"] not in tried]
        if len(read) < self.pages_to_read and todo and "read_page" in names:
            return {"type": "tool", "name": "read_page", "args": {"page_id": todo[0]}}
        return {"type": "answer", "text": cited_answer(goal, read)}


class RealToolModel:
    """A real model behind the same decide() interface (VERIFY: needs a key; not run in this workspace)."""

    def __init__(self, provider, model=None):
        self.provider = provider
        self.model = model or os.getenv("AGENT_MODEL_NAME") or {"claude": "claude-haiku-5-5", "openai": "gpt-6.1-terra"}[provider]
        self.name = f"{provider}:{self.model}"
        self.tokens_in = self.tokens_out = 0
        self._ids = {}

    def _convert(self, messages):
        out = []
        for i, m in enumerate(messages):
            if m["role"] == "user":
                out.append({"role": "user", "content": m["content"]})
            elif m.get("tool_call"):
                out.append({"role": "assistant", "content": [{"type": "tool_use", "id": f"t{i}", "name": m["tool_call"]["name"], "input": m["tool_call"]["args"]}]})
            elif m["role"] == "tool":
                out.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"t{i-1}", "content": m["content"], "is_error": bool(m.get("error"))}]})
            else:
                out.append({"role": "assistant", "content": m["content"]})
        return out

    def decide(self, messages, tools):
        system = ("Answer the user's question using the tools. Search, read the best pages, then answer in 3-5 sentences. "
                  "Cite every fact with [n] and list the sources. Never use a fact you have not read.")
        if self.provider == "claude":
            import anthropic
            r = anthropic.Anthropic().messages.create(model=self.model, max_tokens=800, system=system,
                                                      tools=[t.schema() for t in tools], messages=self._convert(messages))
            self.tokens_in += r.usage.input_tokens
            self.tokens_out += r.usage.output_tokens
            for b in r.content:
                if b.type == "tool_use":
                    return {"type": "tool", "name": b.name, "args": dict(b.input)}
            return {"type": "answer", "text": "".join(b.text for b in r.content if b.type == "text")}
        from openai import OpenAI
        fns = [{"type": "function", "name": t.name, "description": t.description, "parameters": t.schema()["input_schema"]} for t in tools]
        inp = [{"role": "system", "content": system}]
        for i, m in enumerate(messages):
            if m["role"] == "user":
                inp.append({"role": "user", "content": m["content"]})
            elif m.get("tool_call"):
                inp.append({"type": "function_call", "call_id": f"c{i}", "name": m["tool_call"]["name"], "arguments": json.dumps(m["tool_call"]["args"])})
            elif m["role"] == "tool":
                inp.append({"type": "function_call_output", "call_id": f"c{i-1}", "output": m["content"]})
        r = OpenAI().responses.create(model=self.model, input=inp, tools=fns)
        self.tokens_in += r.usage.input_tokens
        self.tokens_out += r.usage.output_tokens
        for item in r.output:
            if item.type == "function_call":
                return {"type": "tool", "name": item.name, "args": json.loads(item.arguments)}
        return {"type": "answer", "text": r.output_text}


def get_model(faults=()):
    which = os.getenv("AGENT_MODEL", "course").lower()
    if which in ("claude", "openai"):
        return RealToolModel(which)
    return CourseModel(faults=faults)
