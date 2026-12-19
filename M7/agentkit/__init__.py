"""agentkit: the small course library for M7 (agents, MCP and voice).

    from agentkit.search import search, read_page          # the offline course web corpus (data/corpus)
    from agentkit.model import get_model                   # the course stand-in model, or a real one (VERIFY)
    from agentkit.lg import StateGraph, START, END          # LangGraph's shape; real LangGraph with USE_LANGGRAPH=1

Everything runs offline with no key. Set AGENT_MODEL=claude or AGENT_MODEL=openai (and the key) to use a real model;
set USE_LANGGRAPH=1 (with `pip install langgraph`) to run the same graphs on real LangGraph.
"""
