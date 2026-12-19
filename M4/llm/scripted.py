"""Offline stand-in models for tool calling (no key, no cost, same answer every run).

NOT real models. They follow a script or simple rules so you can test YOUR loop:
retries, errors, timeouts, step limits, confirmation. Then switch to a real provider
(get_tool_model("claude") etc.) and run the same code.
"""
import itertools
import json

from .fake import rough_tokens
from .tools import AskTools, ModelTurn, Text, ToolCall, ToolResults

_ids = itertools.count(1)


def call(name, **args):
    return ToolCall(f"call_{next(_ids):03d}", name, args)


def last_results(transcript):
    """The ToolResults from the most recent tool round, as (name, dict, is_error)."""
    for item in reversed(transcript):
        if isinstance(item, ToolResults):
            return [(r.name, json.loads(r.content), r.is_error) for r in item.results]
        if isinstance(item, Text) and item.role == "user":
            return []
    return []


def last_user_text(transcript):
    for item in reversed(transcript):
        if isinstance(item, Text) and item.role == "user":
            c = item.content
            return c if isinstance(c, str) else " ".join(p.get("text", "") for p in c if p["type"] == "text")
    return ""


def _tokens(transcript, system):
    n = rough_tokens(system)
    for item in transcript:
        if isinstance(item, Text):
            c = item.content
            n += rough_tokens(c if isinstance(c, str) else json.dumps([p for p in c if p["type"] == "text"]))
            if not isinstance(c, str):
                n += sum(1600 for p in c if p["type"] in ("image", "pdf"))   # images cost a lot of tokens
        elif isinstance(item, AskTools):
            n += sum(rough_tokens(json.dumps(c.args)) + 10 for c in item.calls)
        elif isinstance(item, ToolResults):
            n += sum(rough_tokens(r.content) for r in item.results)
    return n


class RuleModel:
    """policy(transcript) -> ("tools", [ToolCall...]) or ("text", "answer")."""
    provider = "scripted"

    def __init__(self, policy, model="scripted-model", fail_times=0):
        self.policy, self.model, self.fail_times, self.calls = policy, model, fail_times, 0

    def turn(self, transcript, tools=(), system="", max_tokens=800, temperature=0.0):
        self.calls += 1
        if self.calls <= self.fail_times:
            from .errors import Overloaded
            raise Overloaded("529 overloaded (scripted)")
        kind, value = self.policy(transcript)
        tin = _tokens(transcript, system) + sum(rough_tokens(json.dumps(t.for_claude())) for t in tools)
        if kind == "tools":
            return ModelTurn("", value, tin, 20 * len(value), self.model, self.provider)
        return ModelTurn(value, [], tin, rough_tokens(value), self.model, self.provider)
