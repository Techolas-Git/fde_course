"""M7.07 · A tiny MCP client: start the search server and call it, the way Claude Code or an agent would.

    python3 mcp_servers/try_search_server.py           # starts the server as a subprocess over stdio
    python3 mcp_servers/try_search_server.py memory    # connects in-process (fast, for tests)
"""
import asyncio
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp import Client, StdioServerParameters        # noqa: E402


def text(result):
    return " ".join(c.text for c in result.content if getattr(c, "text", None))


async def main(mode="stdio"):
    if mode == "memory":
        from mcp_servers.search_server import server as target
    else:
        target = StdioServerParameters(command=sys.executable, args=[str(HERE / "search_server.py")])
    async with Client(target) as c:
        print(f"connected over {mode} · protocol {c.protocol_version}")
        tools = (await c.list_tools()).tools
        for t in tools:
            print(f"TOOL {t.name}({', '.join(t.input_schema['properties'])}): {t.description.splitlines()[0]}")
        r = await c.call_tool("search", {"query": "electric scooter running cost", "k": 3})
        hits = r.structured_content["result"]
        print("\ncall search('electric scooter running cost', k=3) ->")
        for h in hits:
            print(f"  {h['id']} {h['title']} (score {h['score']})")
        r = await c.call_tool("read_page", {"page_id": hits[0]["id"]})
        page = json.loads(text(r))          # a dict result arrives as JSON text
        print(f"call read_page('{hits[0]['id']}') -> {page['title']}: {page['text'][:80]}...")
        print("\nWhat the model sees when something is wrong:")
        for args in ({"query": ""}, {"query": "solar", "k": 50}):
            r = await c.call_tool("search", args)
            print(f"  search({json.dumps(args)}) -> is_error={r.is_error}: {text(r)}")
        r = await c.call_tool("read_page", {"page_id": "p99"})
        print(f"  read_page('p99') -> is_error={r.is_error}: {text(r)}")
        r = await c.call_tool("search", {"query": 42})
        print(f"  search(query=42) -> is_error={r.is_error}: {text(r).splitlines()[0]} ...")
        res = (await c.list_resources()).resources
        print(f"\nRESOURCE {res[0].uri}: {len(json.loads((await c.read_resource(res[0].uri)).contents[0].text))} pages listed")
        p = await c.get_prompt("research_brief", {"question": "Is a solar water heater worth it?"})
        print(f"PROMPT research_brief -> {p.messages[0].content.text[:90]}...")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "stdio"))
