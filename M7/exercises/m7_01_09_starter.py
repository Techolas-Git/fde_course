"""Exercises for M7.01–M7.04 and M7.09 (the code parts). Written parts are in the Exercises doc.

    python3 exercises/m7_01_09_starter.py          # runs the checks: each says PASS or TODO

E1 (M7.01)  run_my_agent: the agent loop with 2 tools and a step limit
E2 (M7.01)  three guards: repeated call, allowed tools, citations only to pages read
E3 (M7.01)  workflow or agent? for 6 client requests
E4 (M7.02)  a graph with a conditional edge: small talk vs research
E5 (M7.02)  never store: add a vehicle number pattern and safe_to_store()
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.model import CourseModel                  # noqa: E402
from agentkit.tools import RESEARCH_TOOLS, as_text      # noqa: E402
from agentkit.lg import StateGraph, START, END          # noqa: E402


# ---------- E1 ----------
def run_my_agent(goal, model, tools=RESEARCH_TOOLS, max_steps=6):
    """Return {"answer": str, "steps": int, "stopped": "answered" | "step_limit"}.
    TODO: keep a messages list; each step ask model.decide(messages, tools); on "answer" stop;
    on "tool" append the call, run the tool (unknown tool -> an error result), append the result."""
    raise NotImplementedError


# ---------- E2 ----------
def is_repeat(seen, name, args):
    """TODO: True if this exact (name, args) was called before; otherwise remember it and return False."""
    raise NotImplementedError


def allowed(name, allow=("search", "read_page")):
    """TODO: True only for tools on the allow-list."""
    raise NotImplementedError


def cites_only_read(answer, read_ids):
    """TODO: every [pNN] in the answer must be in read_ids."""
    raise NotImplementedError


# ---------- E3 ----------
WORKFLOW_OR_AGENT = {   # TODO: "workflow" or "agent" for each, then write one line of why in the Exercises doc
    "Send every new web-form lead to the CRM and a Slack channel": None,
    "Answer staff questions from 40 HR policy PDFs, citing the page": None,
    "Research 3 competitors' prices from their websites and write a 1-page comparison": None,
    "Every night, copy yesterday's orders from the shop database into a Google Sheet": None,
    "Plan a 3-city sales trip within a budget, checking trains and hotels": None,
    "Reply to a WhatsApp 'where is my order?' with the courier status": None,
}


# ---------- E4 ----------
def build_triage_graph():
    """TODO: nodes classify -> (small_talk | research) -> END.
    classify sets state["kind"] = "small_talk" for hi/hello/thanks, else "research".
    small_talk sets state["answer"] = "Hello! Ask me a question." ; research sets state["answer"] = "searching..."."""
    raise NotImplementedError


# ---------- E5 ----------
NEVER_STORE = {
    "phone number": r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)",
    "email address": r"[\w.+-]+@[\w-]+\.[\w.]+",
    # TODO: "vehicle number": a Kerala registration such as KL-07-AB-1234 or KL 07 AB 1234
}


def safe_to_store(value):
    """TODO: False if any NEVER_STORE pattern matches."""
    raise NotImplementedError


# ---------- checks ----------
def decided(d):
    if any(v is None for v in d.values()):
        raise NotImplementedError
    return all(v in ("workflow", "agent") for v in d.values())


def check(name, fn):
    try:
        ok = fn()
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    except NotImplementedError:
        print(f"TODO  {name}")


if __name__ == "__main__":
    q = "Is rooftop solar worth it for a 3-bedroom home in Kochi?"
    check("E1 answers with citations", lambda: run_my_agent(q, CourseModel())["stopped"] == "answered")
    check("E1 step limit stops a loop", lambda: run_my_agent(q, CourseModel(faults=("loop",)), max_steps=4)["stopped"] == "step_limit")
    check("E2 repeat guard", lambda: (lambda s: not is_repeat(s, "search", {"query": "a"}) and is_repeat(s, "search", {"query": "a"}))(set()))
    check("E2 allow-list", lambda: allowed("search") and not allowed("send_email"))
    check("E2 citations", lambda: cites_only_read("x [p02]", ["p02"]) and not cites_only_read("x [p07]", ["p02"]))
    check("E3 all six decided", lambda: decided(WORKFLOW_OR_AGENT))
    check("E4 triage graph", lambda: build_triage_graph().invoke({"question": "hi"})["answer"].startswith("Hello")
          and build_triage_graph().invoke({"question": "solar cost?"})["kind"] == "research")
    check("E5 never store", lambda: not safe_to_store("my bike is KL-07-AB-1234") and not safe_to_store("call 98470 12345")
          and safe_to_store("likes short answers"))
