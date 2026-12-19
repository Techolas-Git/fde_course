"""Your agents talk to the partner's system through its MCP server (M7.07). In class the server runs in-process
(fast, offline); in production the same calls go over stdio or HTTP to the partner's real server.

    link = Link("retail")             # CASE=<slug> picks your partner
    link.tools()                      # names, and which ones write
    link.call("list_low_stock", {"days_of_cover": 10})
"""
import asyncio
import json
import sys
from pathlib import Path

M9 = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(M9), str(M9 / "shared")]
from mcp import Client                     # noqa: E402
from cases.common.kit import mcp           # noqa: E402
from cases.run import get                  # noqa: E402


class Link:
    def __init__(self, slug):
        self.case = get(slug).CASE
        self.case.load()
        self.server = mcp(self.case)

    async def _tools(self):
        async with Client(self.server) as c:
            return [(t.name, bool(t.annotations and t.annotations.read_only_hint is False)) for t in (await c.list_tools()).tools]

    async def _call(self, name, args):
        async with Client(self.server) as c:
            r = await c.call_tool(name, args)
        text = " ".join(x.text for x in r.content if getattr(x, "text", None))
        if r.is_error:
            raise ValueError(text)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text

    def tools(self):
        return asyncio.run(self._tools())

    def call(self, name, args=None):
        return asyncio.run(self._call(name, args or {}))
