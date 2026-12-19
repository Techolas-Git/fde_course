"""M7.03 · The researcher in the Claude Agent SDK (pip install claude-agent-sdk; Python 3.10+; checked 17 Dec 2026: 0.2.198).

    ANTHROPIC_API_KEY=... python3 sdks/same_agent_claude.py "Is rooftop solar worth it for a 3-bedroom home in Kochi?"

What the SDK gives you: the agent loop (it runs Claude Code's loop), tools as an IN-PROCESS MCP server
(@tool + create_sdk_mcp_server), allowed/disallowed tools, max_turns, hooks (check a tool call before it runs),
sessions, sub-agents. Our search and read_page become MCP tools.

No SDK or no key here -> it says so and runs the course stand-in with the same tools, so the class can compare.
VERIFY in the trainer dry run with a capped key.
"""
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.search import search, read_page          # noqa: E402

SYSTEM = ("You research questions using the search and read_page tools only. Read the best pages before answering. "
          "Answer in 3-5 sentences, cite every fact with [n], and list the sources. Never use a fact you have not read.")


async def with_sdk(question):
    from claude_agent_sdk import (ClaudeAgentOptions, ClaudeSDKClient, AssistantMessage, TextBlock,
                                  create_sdk_mcp_server, tool)

    @tool("search", "Search the web pages. Returns id, title, url, snippet.", {"query": str})
    async def search_tool(args):
        return {"content": [{"type": "text", "text": json.dumps(search(args["query"]))}]}

    @tool("read_page", "Read one page in full by id.", {"page_id": str})
    async def read_tool(args):
        return {"content": [{"type": "text", "text": json.dumps(read_page(args["page_id"]))}]}

    server = create_sdk_mcp_server(name="research", version="1.0.0", tools=[search_tool, read_tool])
    options = ClaudeAgentOptions(system_prompt=SYSTEM, max_turns=8,
                                 mcp_servers={"research": server},
                                 allowed_tools=["mcp__research__search", "mcp__research__read_page"],
                                 disallowed_tools=["Bash", "Write", "Edit", "WebFetch", "WebSearch"])
    async with ClaudeSDKClient(options=options) as client:
        await client.query(question)
        async for msg in client.receive_response():
            if isinstance(msg, AssistantMessage):
                for block in msg.content:
                    if isinstance(block, TextBlock):
                        print(block.text)


def main(question):
    try:
        import claude_agent_sdk  # noqa: F401
        ok = bool(os.getenv("ANTHROPIC_API_KEY"))
    except ImportError:
        ok = False
    if ok:
        asyncio.run(with_sdk(question))
        return
    print("claude-agent-sdk or ANTHROPIC_API_KEY not available here (VERIFY in the dry run).")
    print("Running the course stand-in with the same two tools:\n")
    from agent_loop.from_scratch import run_agent
    r = run_agent(question)
    print("\n" + r["answer"])


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "Is rooftop solar worth it for a 3-bedroom home in Kochi?")
