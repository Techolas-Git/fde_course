"""M7.03 · Three ways to build the same agent, side by side. Facts checked 17 Dec 2026; re-check before teaching.

    python3 sdks/compare.py           # the comparison table
    python3 sdks/compare.py lines     # lines of code for the same researcher in each version
"""
import sys
from pathlib import Path

ROWS = [
    ("", "LangGraph", "Claude Agent SDK", "OpenAI Agents SDK"),
    ("Install", "pip install langgraph (1.3.4)", "pip install claude-agent-sdk (0.2.198)", "pip install openai-agents (0.26.0)"),
    ("The loop", "you draw it (or create_agent)", "built in (Claude Code's loop)", "built in (Runner)"),
    ("Control", "highest: every step and edge", "medium: hooks, allowed tools", "medium: guardrails, handoffs"),
    ("Speed to build", "slowest", "fast", "fast"),
    ("Models", "any provider", "Claude models", "OpenAI + other providers"),
    ("Tools / MCP", "tools; MCP via adapters", "in-process MCP servers + MCP", "function tools + MCP"),
    ("Several agents", "sub-graphs, supervisor", "sub-agents", "handoffs, agents as tools"),
    ("Memory", "checkpointers + stores", "sessions", "sessions"),
    ("Tracing", "LangSmith (or your own)", "via hooks / logs", "built-in tracing"),
    ("Languages", "Python, TypeScript", "Python, TypeScript", "Python, TypeScript"),
    ("Lock-in", "low", "Claude", "medium"),
]


def table():
    w = [16, 31, 40, 32]
    for i, r in enumerate(ROWS):
        print("".join(c.ljust(n) for c, n in zip(r, w)))
        if i == 0:
            print("-" * sum(w))


def count(path):
    """Non-blank lines that are code: not comments, not the docstring at the top."""
    src = path.read_text()
    body = src.split('"""', 2)[2] if src.lstrip().startswith('"""') else src
    return sum(1 for l in body.split("\n") if l.strip() and not l.strip().startswith("#"))


def lines():
    root = Path(__file__).resolve().parent.parent
    files = {"from scratch (M7.01)": "agent_loop/from_scratch.py", "LangGraph-style graph": "graphs/researcher_graph.py",
             "Claude Agent SDK": "sdks/same_agent_claude.py", "OpenAI Agents SDK": "sdks/same_agent_openai.py"}
    for name, f in files.items():
        print(f"{name:<24} {count(root / f):>4} lines of code   ({f})")


if __name__ == "__main__":
    lines() if sys.argv[1:] == ["lines"] else table()
