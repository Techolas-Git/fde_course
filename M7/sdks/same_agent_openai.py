"""M7.03 · The researcher in the OpenAI Agents SDK (pip install openai-agents; Python 3.10+; checked 17 Dec 2026: 0.26.0).

    OPENAI_API_KEY=... python3 sdks/same_agent_openai.py "Is rooftop solar worth it for a 3-bedroom home in Kochi?"

What the SDK gives you: Agent (instructions + tools), Runner (the loop, max_turns), @function_tool (a Python
function becomes a tool, schema from the type hints), handoffs between agents, guardrails on input/output,
sessions (history kept for you), tracing (every run recorded), MCP servers as tools.

No SDK or no key here -> it says so and runs the course stand-in with the same tools. VERIFY in the dry run.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.search import search, read_page          # noqa: E402

INSTRUCTIONS = ("You research questions using the search and read_page tools only. Read the best pages before answering. "
                "Answer in 3-5 sentences, cite every fact with [n], and list the sources. Never use a fact you have not read.")


def with_sdk(question):
    from agents import Agent, Runner, function_tool

    @function_tool
    def search_pages(query: str) -> str:
        """Search the web pages. Returns id, title, url, snippet."""
        return json.dumps(search(query))

    @function_tool
    def read(page_id: str) -> str:
        """Read one page in full by id."""
        return json.dumps(read_page(page_id))

    agent = Agent(name="Researcher", instructions=INSTRUCTIONS, tools=[search_pages, read])
    result = Runner.run_sync(agent, question, max_turns=8)
    print(result.final_output)


def main(question):
    try:
        import agents  # noqa: F401
        ok = bool(os.getenv("OPENAI_API_KEY"))
    except ImportError:
        ok = False
    if ok:
        with_sdk(question)
        return
    print("openai-agents or OPENAI_API_KEY not available here (VERIFY in the dry run).")
    print("Running the course stand-in with the same two tools:\n")
    from agent_loop.from_scratch import run_agent
    r = run_agent(question)
    print("\n" + r["answer"])


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "Is rooftop solar worth it for a 3-bedroom home in Kochi?")
