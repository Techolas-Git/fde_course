"""M7.05 · The research assistant team as ONE LangGraph graph (the instructor demo).

    python3 research_team/langgraph_team.py                 # run it, streaming each step with its cost
    python3 research_team/langgraph_team.py draw            # the graph
    python3 research_team/langgraph_team.py "your question"

    plan -> research (3-4 researchers at once) -> write -> critic --(problems, rounds left)--> write
                                                                  \\--(approved or limit)----> END
M7.08 adds an `approve` node before END: the brief waits for a person (approval/interrupt_resume.py).

The fan-out: real LangGraph runs parallel branches with Send(); the course stand-in runs the researchers in
threads INSIDE the research node. Same result, same model calls; only the drawing differs.
"""
import operator
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Annotated, TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.lg import StateGraph, START, END, interrupt               # noqa: E402
from research_team.agents import Meter, planner, researcher, writer, critic, sources_in  # noqa: E402

MAX_ROUNDS = 2


class TeamState(TypedDict, total=False):
    question: str
    subs: list
    findings: Annotated[list, operator.add]       # each researcher ADDS its finding (a reducer)
    brief: str
    problems: list
    rounds: int
    decision: dict
    published: bool


def build(meter=None, checkpointer=None, approval=False, faulty_writer=False):
    meter = meter or Meter()

    def plan(s):
        return {"subs": planner(s["question"], meter), "rounds": 0}

    def research(s):
        with ThreadPoolExecutor(max_workers=4) as ex:
            answers = list(ex.map(lambda q: researcher(q, meter), s["subs"]))
        return {"findings": [[q, a] for q, a in zip(s["subs"], answers)]}

    def write(s):
        return {"brief": writer(s["question"], [tuple(f) for f in s["findings"]], meter, faulty=faulty_writer),
                "rounds": s.get("rounds", 0) + 1}

    def check(s):
        return {"problems": critic(s["brief"], meter)}

    def after_critic(s):
        if not s["problems"]:
            return "approve" if approval else END
        return "write" if s["rounds"] < MAX_ROUNDS else ("approve" if approval else END)

    def approve(s):
        """M7.08: the run stops here until a person answers (approve / edit / reject)."""
        answer = interrupt({"action": "publish research brief", "brief": s["brief"],
                            "critic": s.get("problems") or "approved", "options": ["approve", "edit", "reject"]})
        return {"decision": answer}

    def publish(s):
        d = s.get("decision") or {}
        if d.get("choice") == "edit":
            return {"brief": d["text"], "published": True}
        return {"published": d.get("choice") == "approve"}

    g = StateGraph(TeamState)
    for name, fn in [("plan", plan), ("research", research), ("write", write), ("critic", check)]:
        g.add_node(name, fn)
    g.add_edge(START, "plan")
    g.add_edge("plan", "research")
    g.add_edge("research", "write")
    g.add_edge("write", "critic")
    targets = {"write": "write", END: END}
    if approval:
        g.add_node("approve", approve)
        g.add_node("publish", publish)
        targets = {"write": "write", "approve": "approve"}
        g.add_edge("approve", "publish")
        g.add_edge("publish", END)
    g.add_conditional_edges("critic", after_critic, targets)
    return g.compile(checkpointer=checkpointer)


def run(question, **kw):
    meter = Meter()
    app = build(meter, **kw)
    state = {}
    for n, upd in enumerate(app.stream({"question": question}), 1):
        node, info = next(iter(upd.items()))
        state.update({k: v for k, v in info.items() if k != "findings"})
        if node == "plan":
            shown = f"{len(info['subs'])} sub-questions: " + " | ".join(info["subs"])
        elif node == "research":
            shown = ", ".join(f"{sources_in(a)} src" for _, a in info["findings"]) + " (researchers ran at the same time)"
        elif node == "write":
            shown = f"brief v{info['rounds']} with {sources_in(info['brief'])} sources"
        else:
            shown = "approved" if not info["problems"] else "; ".join(info["problems"])
        print(f"step {n}: {node:<8} -> {shown[:110]}   [{meter.line()}]")
    return state, meter


if __name__ == "__main__":
    if sys.argv[1:] == ["draw"]:
        print(build().draw_ascii())
        print("\nWith approval (M7.08):\n" + build(approval=True).draw_ascii())
        sys.exit()
    q = " ".join(sys.argv[1:]) or "Should a Kochi family go for rooftop solar and an electric scooter?"
    state, meter = run(q)
    print("\n" + state["brief"])
    print(f"\nTotal: {meter.line()}")
