"""M7.07 · The research team's search tools as an MCP server (real MCP, official Python SDK).

    python3 mcp_servers/search_server.py                       # runs over stdio (what Antigravity starts)
    python3 mcp_servers/search_server.py http                  # runs over Streamable HTTP on port 8765
    python3 mcp_servers/try_search_server.py                   # a small client that calls it
    npx @modelcontextprotocol/inspector python3 mcp_servers/search_server.py     # test it in MCP Inspector
    # Antigravity: add it to .agents/mcp_config.json (template: mcp_servers/mcp_config.example.json)

What it offers:
  tools      search(query, k), read_page(page_id)      the model CALLS these
  resource   corpus://pages                            the app READS this (a list of pages, for context)
  prompt     research_brief(question)                  the user PICKS this (a ready-made instruction)

Python SDK: `mcp` 2.x (2.3.0 here; spec 2026-07-28). In 2.x, FastMCP was renamed MCPServer
(from mcp.server.mcpserver import MCPServer). Code written for mcp 1.x uses `from mcp.server.fastmcp import FastMCP`.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mcp.server.mcpserver import MCPServer                       # noqa: E402
from mcp.server.mcpserver.exceptions import ToolError            # noqa: E402
from agentkit import search as S                                  # noqa: E402

server = MCPServer("course-search", instructions="Search and read the course's web pages (all course-made). "
                   "Search with short keyword queries, then read a page before you quote it.", log_level="ERROR")


@server.tool()
def search(query: str, k: int = 5) -> list[dict]:
    """Search the course web pages. Returns up to k results (1-10): id, title, url, snippet, score.
    Use 2-6 keywords, e.g. "rooftop solar cost kochi". Read a page with read_page before quoting it."""
    query = query.strip()
    if not query:
        raise ToolError("query is empty: give 2-6 keywords, e.g. 'electric scooter running cost'")
    if len(query) > 200:
        raise ToolError("query is too long: use 2-6 keywords, not a whole paragraph")
    if not 1 <= k <= 10:
        raise ToolError("k must be between 1 and 10")
    return S.search(query, k)


@server.tool()
def read_page(page_id: str) -> dict:
    """Read one page in full by its id from search results (e.g. "p05"): title, url, updated date, text."""
    try:
        return S.read_page(page_id)
    except KeyError:
        raise ToolError(f"no page with id {page_id!r}: use an id from search results, like 'p05'") from None


@server.resource("corpus://pages", mime_type="application/json")
def corpus_pages() -> str:
    """The list of pages the search covers (id, title, updated): context for the app, not a tool."""
    return json.dumps([{"id": p["id"], "title": p["title"], "updated": p["updated"]} for p in S.pages()], indent=1)


@server.prompt()
def research_brief(question: str) -> str:
    """A ready-made instruction: research a question with these tools and write a cited brief."""
    return (f"Research this question using the course-search tools: {question}\n"
            "Search with short keywords, read the 2-3 best pages, then answer in at most 5 sentences. "
            "Cite every fact with [n] and end with a Sources list. If the pages don't answer it, say so.")


if __name__ == "__main__":
    if sys.argv[1:] == ["http"]:
        server.run("streamable-http", port=8765)
    else:
        server.run()                     # stdio
