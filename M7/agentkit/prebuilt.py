"""The ready-made 'ReAct' agent (M7.02): a model node and a tools node in a loop.

Real LangGraph v1 deprecated `langgraph.prebuilt.create_react_agent`; use LangChain's
`from langchain.agents import create_agent` (it runs on LangGraph). This stand-in has the same idea and a
similar call: create_agent(model, tools, system_prompt=...). Every step is a MODEL decision.
"""
import json

from .lg import StateGraph, START, END
from .tools import as_text


def create_agent(model, tools, system_prompt="", max_steps=8):
    by_name = {t.name: t for t in tools}

    def call_model(state):
        msgs = state["messages"]
        if sum(1 for m in msgs if m.get("tool_call")) >= max_steps:
            return {"messages": msgs + [{"role": "assistant", "content": "Stopped: step limit reached."}], "done": True}
        d = model.decide(msgs, tools)
        if d["type"] == "answer":
            return {"messages": msgs + [{"role": "assistant", "content": d["text"]}], "done": True}
        return {"messages": msgs + [{"role": "assistant", "tool_call": {"name": d["name"], "args": d["args"]}}], "done": False}

    def call_tools(state):
        call = state["messages"][-1]["tool_call"]
        tool = by_name.get(call["name"])
        out = tool.run(call["args"]) if tool else {"error": f"unknown tool {call['name']!r}"}
        return {"messages": state["messages"] + [{"role": "tool", "name": call["name"], "content": as_text(out), "error": "error" in out}]}

    g = StateGraph(dict)
    g.add_node("model", call_model)
    g.add_node("tools", call_tools)
    g.add_edge(START, "model")
    g.add_conditional_edges("model", lambda s: END if s["done"] else "tools", {END: END, "tools": "tools"})
    g.add_edge("tools", "model")
    return g.compile()


def final_answer(state):
    return state["messages"][-1].get("content", "")


def tool_calls(state):
    return [m["tool_call"] for m in state["messages"] if m.get("tool_call")]


__all__ = ["create_agent", "final_answer", "tool_calls", "json"]
