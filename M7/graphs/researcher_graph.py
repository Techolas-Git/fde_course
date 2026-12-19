"""M7.01–M7.02 · The researcher as a LangGraph-style graph: search -> read (loop) -> write.

    python3 graphs/researcher_graph.py            # run it, streaming each step, then draw the graph
    python3 graphs/researcher_graph.py draw       # just the drawing

State is a typed dict. `pages` uses a REDUCER (Annotated[list, operator.add]): each read ADDS a page instead of
replacing the list. The conditional edge after `read` decides: read another page, or write.
"""
import operator
import sys
from pathlib import Path
from typing import Annotated, TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.lg import StateGraph, START, END                       # noqa: E402  (real LangGraph with USE_LANGGRAPH=1)
from agentkit.search import search, read_page, words, useful        # noqa: E402
from agentkit.model import cited_answer                              # noqa: E402

PAGES_WANTED = 3


class ResearchState(TypedDict):
    question: str
    hits: list
    pages: Annotated[list, operator.add]          # reducer: updates are ADDED
    answer: str


def do_search(state):
    return {"hits": useful(search(" ".join(words(state["question"])[:6])))}


def do_read(state):
    done = {p["id"] for p in state.get("pages", [])}
    nxt = next(h for h in state["hits"] if h["id"] not in done)
    p = read_page(nxt["id"])
    return {"pages": [{"id": p["id"], "title": p["title"]}]}


def enough(state):
    """The conditional edge: another page, or write the answer?"""
    read = len(state.get("pages", []))
    return "write" if read >= PAGES_WANTED or read >= len(state["hits"]) else "read"


def route_after_search(state):
    return "read" if state["hits"] else "write"


def do_write(state):
    return {"answer": cited_answer(state["question"], [p["id"] for p in state.get("pages", [])])}


def build(checkpointer=None, read_node=do_read):
    g = StateGraph(ResearchState)
    g.add_node("search", do_search)
    g.add_node("read", read_node)
    g.add_node("write", do_write)
    g.add_edge(START, "search")
    g.add_conditional_edges("search", route_after_search, {"read": "read", "write": "write"})
    g.add_conditional_edges("read", enough, {"read": "read", "write": "write"})
    g.add_edge("write", END)
    return g.compile(checkpointer=checkpointer)


if __name__ == "__main__":
    app = build()
    if sys.argv[1:] == ["draw"]:
        print(app.draw_ascii())
        sys.exit()
    q = " ".join(sys.argv[1:]) or "How much does an electric scooter save on a daily commute?"
    final = {}
    for n, update in enumerate(app.stream({"question": q}), 1):
        node = next(iter(update))
        info = update[node]
        shown = (f"{len(info['hits'])} useful results" if node == "search" else
                 f"read {info['pages'][0]['id']} {info['pages'][0]['title']}" if node == "read" else "answer written")
        print(f"step {n}: {node:<6} -> {shown}")
        final.update(info)
    print("\n" + final["answer"])
    print("\nThe graph:\n" + app.draw_ascii())
