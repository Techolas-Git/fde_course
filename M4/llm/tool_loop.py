"""The tool-calling loop (M4.11).

    model asks  ->  app checks + runs the tool  ->  result goes back  ->  model answers
                         (repeat, at most max_steps times)

Everything that can go wrong is handled HERE, in our code, not left to the model:
  * unknown tool or bad arguments   -> an error result goes back to the model
  * the tool raises an exception    -> an error result goes back (never swallow it)
  * the tool takes too long         -> TIMEOUT error result goes back
  * a tool that changes data        -> only runs if confirm(call) says yes
  * the model call itself fails     -> with_retries (backoff) from M4.02
  * the loop never ends             -> stop after max_steps with a clear message
"""
import concurrent.futures as cf
import time
from dataclasses import dataclass, field
from typing import Callable, List, Optional

from jsonschema import Draft202012Validator

from .retry import with_retries
from .tools import AskTools, ModelTurn, Text, Tool, ToolCall, ToolResult, ToolResults, as_json

STEP_LIMIT_MESSAGE = ("Sorry, I couldn't finish that. I've passed your question to our team, "
                      "and someone will reply soon.")


@dataclass
class LoopResult:
    answer: str
    stopped: str                      # "answered" | "step_limit"
    steps: int
    transcript: list
    log: List[str] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0


_pool = cf.ThreadPoolExecutor(max_workers=4)


def run_tool(tool: Tool, call: ToolCall, confirm: Optional[Callable[[ToolCall], bool]] = None) -> ToolResult:
    """Check and run ONE tool call. Always returns a ToolResult, never raises."""
    errors = sorted(Draft202012Validator(tool.input_schema).iter_errors(call.args), key=lambda e: e.path)
    if errors:
        msg = "; ".join(f"{'/'.join(map(str, e.path)) or 'input'}: {e.message}" for e in errors[:3])
        return ToolResult(call.id, call.name, as_json({"error": "INVALID_ARGUMENTS", "detail": msg}), True)
    if not tool.read_only:
        if confirm is None or not confirm(call):
            return ToolResult(call.id, call.name, as_json({
                "error": "NEEDS_CONFIRMATION",
                "detail": "Not done. Show the customer exactly what will happen and ask them to reply YES."}), True)
    fut = _pool.submit(tool.fn, **call.args)
    try:
        value = fut.result(timeout=tool.timeout)
    except cf.TimeoutError:
        return ToolResult(call.id, call.name, as_json({"error": "TIMEOUT", "detail": f"{tool.name} took longer than {tool.timeout} s"}), True)
    except Exception as e:                                  # the tool failed: tell the model, don't hide it
        return ToolResult(call.id, call.name, as_json({"error": type(e).__name__, "detail": str(e)}), True)
    return ToolResult(call.id, call.name, as_json(value))


def run_tool_loop(model, question, tools: List[Tool], system="", max_steps=5, history=None,
                  confirm=None, log=print, retry_kw=None) -> LoopResult:
    by_name = {t.name: t for t in tools}
    transcript = list(history or []) + [Text("user", question)]
    lines, tin, tout = [], 0, 0

    def say(s):
        lines.append(s)
        log(s)

    for step in range(1, max_steps + 1):
        turn: ModelTurn = with_retries(lambda: model.turn(transcript, tools, system), log=say, **(retry_kw or {}))
        tin, tout = tin + turn.input_tokens, tout + turn.output_tokens
        if not turn.wants_tools:
            transcript.append(Text("assistant", turn.text))
            say(f"step {step}: model answered")
            return LoopResult(turn.text, "answered", step, transcript, lines, tin, tout)
        transcript.append(AskTools(turn.calls, turn.text))
        results = []
        for call in turn.calls:
            tool = by_name.get(call.name)
            if tool is None:
                res = ToolResult(call.id, call.name, as_json({"error": "UNKNOWN_TOOL",
                                                              "detail": f"use one of {sorted(by_name)}"}), True)
            else:
                res = run_tool(tool, call, confirm)
            say(f"step {step}: {call.name}({as_json(call.args)}) -> {'ERROR ' if res.is_error else ''}{res.content[:90]}")
            results.append(res)
        transcript.append(ToolResults(results))
    say(f"stopped: step limit ({max_steps}) reached")
    return LoopResult(STEP_LIMIT_MESSAGE, "step_limit", max_steps, transcript, lines, tin, tout)
