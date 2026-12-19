"""M7.07 -> M7.12 · Check your Sheets MCP server against the brief. Prints PASS or TODO for each item.

    python3 mcp_servers/sheets_server/check_server.py

It talks to your server through a real MCP client, on a temporary copy of the spreadsheets (your data is safe).
PASS here does not mean full marks: the explain check, your tests and your README are marked by a person.
"""
import asyncio
import importlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

M7 = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(M7))
from mcp import Client  # noqa: E402


def fresh(read_only=False):
    tmp = Path(tempfile.mkdtemp()) / "sheets.json"
    shutil.copy(M7 / "data" / "sheets" / "course_sheets.json", tmp)
    os.environ["SHEETS_FAKE_FILE"] = str(tmp)
    os.environ["SHEETS_READ_ONLY"] = "1" if read_only else "0"
    import mcp_servers.sheets_server.server as srv
    return importlib.reload(srv), tmp


async def call(c, tool, args):
    r = await c.call_tool(tool, args)
    body = " ".join(x.text for x in r.content if getattr(x, "text", None))
    return r.is_error, body


async def run():
    results = []
    srv, tmp = fresh()
    async with Client(srv.server) as c:
        tools = {t.name: t for t in (await c.list_tools()).tools}
        results.append(("4+ tools, each with a clear description", len(tools) >= 4 and all(len(t.description) > 40 for t in tools.values())))
        results.append(("no tool takes a spreadsheet id", not any("spreadsheet" in p.lower() for t in tools.values() for p in t.input_schema["properties"])))
        err, body = await call(c, "find_rows", {"sheet": "Sales", "column": "branch", "equals": "b2"})
        ok = not err and json.loads(body).get("matches", 0) > 0
        results.append(("find_rows finds Sales rows for branch B2", ok))
        err, body = await call(c, "find_rows", {"sheet": "Sales", "column": "city", "equals": "Kochi"})
        results.append(("find_rows: unknown column -> error that lists the columns", err and "branch" in body))
        row = ["2026-12-01", "B1", "P01", 2, 420, ""]
        before = tmp.read_text()
        err, body = await call(c, "append_row", {"sheet": "Sales", "values": row})
        results.append(("append_row without confirm writes nothing (preview)", not err and "preview" in body and tmp.read_text() == before))
        err, body = await call(c, "append_row", {"sheet": "Sales", "values": row, "confirm": True})
        results.append(("append_row with confirm=true writes the row", not err and tmp.read_text() != before))
        err, body = await call(c, "append_row", {"sheet": "Sales", "values": ["2026-12-01", "B1", "P01", 2, 420, "=HYPERLINK(\"x\")"], "confirm": True})
        results.append(("append_row refuses text starting with =", err and "TODO" not in body))
        err, body = await call(c, "append_row", {"sheet": "Sales", "values": ["2026-12-01", "B1"], "confirm": True})
        results.append(("append_row refuses the wrong number of values", err and "TODO" not in body))
        err, body = await call(c, "read_range", {"range": "Sales"})
        results.append(("read_range flags the cell with hidden instructions", not err and "warning" in json.loads(body)))
    srv, _ = fresh(read_only=True)
    async with Client(srv.server) as c:
        names = {t.name for t in (await c.list_tools()).tools}
        results.append(("SHEETS_READ_ONLY=1 leaves no write tool", "append_row" not in names))
    tests = list((M7 / "mcp_servers" / "sheets_server").glob("tests/test_*.py")) + list((M7 / "tests").glob("test_sheets*.py"))
    results.append(("you wrote a tests file (mcp_servers/sheets_server/tests/test_*.py)", bool(tests)))
    readme = M7 / "mcp_servers" / "sheets_server" / "README.md"
    results.append(("README.md shows Claude Code and an agent using it", readme.exists() and "claude mcp add" in readme.read_text()))
    for name, ok in results:
        print(f"{'PASS' if ok else 'TODO'}  {name}")
    print(f"\n{sum(ok for _, ok in results)} of {len(results)} done.")


if __name__ == "__main__":
    asyncio.run(run())
