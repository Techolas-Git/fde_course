"""Exercises E3-E4 for M9.01-M9.02 (code parts; E1, E2 and E5 are written, in the Exercises docs).

    python3 exercises/m9_01_02_starter.py          # each check says PASS or TODO

E3 (M9.01)  first_look(slug): before the discovery call, look at your partner's system THROUGH ITS MCP SERVER
            (as your agents will): return {"tools": [...names...], "read_tools": n, "write_tools": n}
E4 (M9.02)  measurable(line): is a success metric measurable? It needs a BASELINE, a TARGET and HOW it is
            measured. Return the list of missing parts: [] means measurable.
"""
import asyncio
import re  # noqa: F401  (useful for E4)
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / "shared")]
from mcp import Client                     # noqa: E402
from cases.common.kit import mcp           # noqa: E402
from cases.run import get                  # noqa: E402


# ---------- E3 (M9.01) ----------
async def first_look(slug):
    """TODO: open a Client on mcp(get(slug).CASE); list its tools; a tool is a WRITE tool when its
    annotations.read_only_hint is False. Return {"tools": sorted names, "read_tools": n, "write_tools": n}."""
    raise NotImplementedError


# ---------- E4 (M9.02) ----------
def measurable(line):
    """TODO: return the missing parts among "baseline", "target", "how measured".
    baseline: the line mentions 'baseline' or 'today' or 'now' with a number;
    target: it mentions 'target' or 'to' / 'under' / 'at least' followed by a number;
    how measured: it mentions 'measured' or 'from' (traces, CRM, the system, a survey...).
    measurable("Faster replies") -> ["baseline", "target", "how measured"]"""
    raise NotImplementedError


def _checks():
    out = []
    try:
        r = asyncio.run(first_look("banking"))
        out.append(("E3 banking: 6 tools, 2 write", r["read_tools"] == 4 and r["write_tools"] == 2 and len(r["tools"]) == 6))
    except NotImplementedError:
        out.append(("E3 first_look", None))
    try:
        out.append(("E4 vague metric misses all three", measurable("Faster replies") == ["baseline", "target", "how measured"]))
        out.append(("E4 good metric", measurable("First reply within 5 min: baseline 23% within 1 h today, target 95%, measured from trace timestamps") == []))
        out.append(("E4 no baseline", measurable("Target 90% qualified, measured from the CRM") == ["baseline"]))
    except NotImplementedError:
        out.append(("E4 measurable", None))
    return out


if __name__ == "__main__":
    for name, ok in _checks():
        print(f"{'TODO' if ok is None else 'PASS' if ok else 'FAIL'}  {name}")
