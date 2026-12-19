"""The loop's safety rules, tested offline with scripted models."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm.router import cascade, has_personal_data
from llm.scripted import RuleModel, call
from llm.tool_loop import run_tool, run_tool_loop
from llm.tools import Tool, ToolCall

ECHO = Tool("echo", "Echo text back.", {"type": "object", "properties": {"text": {"type": "string", "maxLength": 20}},
                                         "required": ["text"], "additionalProperties": False}, lambda text: {"echo": text})


def test_bad_arguments_go_back_as_an_error():
    res = run_tool(ECHO, ToolCall("1", "echo", {"text": "x" * 50}))
    assert res.is_error and "INVALID_ARGUMENTS" in res.content


def test_tool_exception_is_returned_not_swallowed():
    boom = Tool("boom", "fails", {"type": "object"}, lambda: 1 / 0)
    res = run_tool(boom, ToolCall("1", "boom", {}))
    assert res.is_error and "ZeroDivisionError" in res.content


def test_timeout():
    slow = Tool("slow", "slow", {"type": "object"}, lambda: time.sleep(2), timeout=0.2)
    res = run_tool(slow, ToolCall("1", "slow", {}))
    assert res.is_error and "TIMEOUT" in res.content


def test_write_tool_needs_confirmation():
    write = Tool("write", "changes data", {"type": "object"}, lambda: "done", read_only=False)
    assert "NEEDS_CONFIRMATION" in run_tool(write, ToolCall("1", "write", {})).content
    assert run_tool(write, ToolCall("1", "write", {}), confirm=lambda c: True).content == '"done"'


def test_step_limit_stops_a_runaway_loop():
    r = run_tool_loop(RuleModel(lambda t: ("tools", [call("echo", text="again")])), "go", [ECHO], max_steps=3, log=lambda s: None)
    assert r.stopped == "step_limit" and r.steps == 3


def test_unknown_tool():
    r = run_tool_loop(RuleModel(lambda t: ("tools", [call("rm_rf", path="/")]) if len(t) == 1 else ("text", "ok")),
                      "go", [ECHO], log=lambda s: None)
    assert "UNKNOWN_TOOL" in r.log[0]


def test_personal_data_detector():
    assert has_personal_data("call me on 9847012345")
    assert not has_personal_data("Where is NK-10234?")


class Fixed:
    def __init__(self, name, label, conf):
        self.name, self.label, self.conf = name, label, conf

    def classify(self, text):
        return self.label, self.conf, 100, 3


def test_cascade_escalates_only_when_unsure():
    assert cascade("x", Fixed("small", "return", 0.9), Fixed("big", "other", 0.95)).model == "small"
    assert cascade("x", Fixed("small", "return", 0.5), Fixed("big", "other", 0.95)).model == "big"
