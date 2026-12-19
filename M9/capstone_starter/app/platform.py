"""SPRINT 1 WALKING SKELETON (M9.06): one thin request end to end, through every layer you will need.

    message -> intake -> agent_one (one read tool on the partner's system, through MCP) -> guard -> reply
               (traced; costed; PII masked)

It does almost nothing useful yet, on purpose: sprint 1 proves the PIPES work (repo, CI with evals, the partner's
system, tracing, deploy). Sprints 2-5 replace each TODO with real agents. Keep the shape; grow the insides.
"""
import os
import time

from agentkit.lg import END, START, MemorySaver, StateGraph
from app.mcp_link import Link
from pii.redact import redact
from tracing import get_client

THIN_SLICE = {   # the one read call each case's skeleton makes (replace in sprint 2)
    "banking": ("list_applications", {"status": "new"}), "healthcare": ("list_doctors", {}),
    "retail": ("list_low_stock", {"days_of_cover": 10}), "logistics": ("hub_summary", {}),
    "education": ("at_risk_students", {}), "realestate": ("list_new_leads", {"hours": 24}),
}
PROMISES = ("guarantee", "100%", "discount of", "approved today")


def _size(result):
    if isinstance(result, list):
        return f"{len(result)} records"
    if isinstance(result, dict):
        n = result.get("count")
        return f"{n} records" if n is not None else f"{len(result)} fields"
    return "a result"


class Platform:
    def __init__(self, slug=None):
        self.slug = slug or os.environ.get("CASE", "retail")
        self.link = Link(self.slug)
        self.graph = self._build()
        self.n = 0

    def _build(self):
        def intake(s):                       # TODO sprint 2: real rules (what does this person want?)
            return {"intent": "status", "message_masked": redact(s["message"])}

        def agent_one(s):                    # TODO sprint 2: your first real agent
            tool, args = THIN_SLICE[self.slug]
            result = self.link.call(tool, args)
            return {"evidence": {"tool": tool, "args": args, "size": _size(result)},
                    "reply": f"From {self.link.case.name}'s system ({tool}): {_size(result)}."}

        def guard(s):                        # TODO sprint 3/M9.11: your track's guardrails
            bad = [p for p in PROMISES if p in s["reply"].lower()]
            return {"blocked": bad, "reply": s["reply"] if not bad else "I can't promise that. A staff member will help you."}

        g = StateGraph(dict)
        for name, fn in [("intake", intake), ("agent_one", agent_one), ("guard", guard)]:
            g.add_node(name, fn)
        g.add_edge(START, "intake")
        g.add_edge("intake", "agent_one")
        g.add_edge("agent_one", "guard")
        g.add_edge("guard", END)
        return g.compile(checkpointer=MemorySaver())

    def handle(self, message, user="anonymous"):
        self.n += 1
        t0 = time.perf_counter()
        with get_client().start_as_current_observation(as_type="span", name="request", input={"message": redact(message)}) as root:
            out = self.graph.invoke({"message": message, "user": user}, {"configurable": {"thread_id": f"r{self.n}"}})
            root.update(output={"reply": out["reply"], "evidence": out["evidence"]})
        return {"reply": out["reply"], "evidence": out["evidence"], "blocked": out["blocked"],
                "latency_ms": round((time.perf_counter() - t0) * 1000, 1), "cost_rs": 0.0}
