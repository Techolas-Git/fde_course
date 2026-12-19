"""M7.07 · The same agent loop as M7.01, but its tools come from an MCP server instead of Python functions.

    python3 mcp_servers/agent_with_mcp.py "How much does an electric scooter save on a daily commute?"

The agent asks the server which tools it has (list_tools), shows them to the model, and runs each tool the
model picks with call_tool. Swap the server and the agent gets new tools without a code change; the same
server also works in Claude Code. (With real LangGraph: pip install langchain-mcp-adapters; VERIFY.)
"""
import asyncio
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp import Client, StdioServerParameters        # noqa: E402
from agentkit.model import get_model, rupees          # noqa: E402
from agentkit.tools import Tool, as_text              # noqa: E402

JSON_TO_PY = {"string": str, "integer": int, "number": float, "boolean": bool}


def to_course_tool(t):
    props = t.input_schema.get("properties", {})
    return Tool(t.name, t.description, {k: JSON_TO_PY.get(v.get("type"), str) for k, v in props.items()},
                fn=None, required=tuple(t.input_schema.get("required", [])))


async def run(goal, max_steps=8, server=None):
    server = server or StdioServerParameters(command=sys.executable, args=[str(HERE / "search_server.py")])
    model = get_model()
    async with Client(server) as c:
        tools = [to_course_tool(t) for t in (await c.list_tools()).tools]
        print(f"tools from the MCP server: {[t.name for t in tools]}")
        messages = [{"role": "user", "content": goal}]
        for step in range(1, max_steps + 1):
            d = model.decide(messages, tools)
            if d["type"] == "answer":
                print(f"step {step}: answer")
                return d["text"], model
            r = await c.call_tool(d["name"], d["args"])
            body = " ".join(x.text for x in r.content if getattr(x, "text", None))
            if r.is_error:
                out = {"error": body}
            elif r.structured_content and "result" in r.structured_content:     # lists arrive here
                out = {"result": r.structured_content["result"]}
            else:                                                                # a dict arrives as JSON text
                out = {"result": json.loads(body)}
            print(f"step {step}: {d['name']}({json.dumps(d['args'])}) -> {'ERROR ' + body if r.is_error else 'ok'}")
            messages += [{"role": "assistant", "tool_call": {"name": d["name"], "args": d["args"]}},
                         {"role": "tool", "name": d["name"], "content": as_text(out), "error": r.is_error}]
        return "Stopped: step limit reached.", model


if __name__ == "__main__":
    goal = " ".join(sys.argv[1:]) or "How much does an electric scooter save on a daily commute?"
    answer, model = asyncio.run(run(goal))
    print("\n" + answer)
    print(f"\nmodel: {model.name} · Rs {rupees(model.tokens_in, model.tokens_out):.4f}")
