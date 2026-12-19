"""M7.06 · The same 2-agent pipeline (researcher -> writer) in LangGraph and in CrewAI, measured.

    python3 research_team/compare_frameworks.py

Both use the same course stand-in model and the same tools, so the differences come from the framework:
how many model calls it makes, how many tokens each call carries, and how much code you write.
Token counts are estimates (4 characters ~ 1 token); rupees at the course rate.
"""
import inspect
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.crew import Agent, Task, Crew                # noqa: E402
from agentkit.lg import StateGraph, START, END              # noqa: E402
from agentkit.model import rupees                           # noqa: E402
from agentkit.tools import RESEARCH_TOOLS                   # noqa: E402
from research_team.agents import Meter, researcher, writer  # noqa: E402

QUESTIONS = ["How much does an electric scooter save on a daily commute?",
             "Is rooftop solar worth it for a 3-bedroom home in Kochi?",
             "Should a home bakery in Kochi sell online or open a shop?"]


def langgraph_pipeline(question, meter):
    g = StateGraph(dict)
    g.add_node("research", lambda s: {"finding": researcher(s["q"], meter)})
    g.add_node("write", lambda s: {"brief": writer(s["q"], [(s["q"], s["finding"])], meter)})
    g.add_edge(START, "research")
    g.add_edge("research", "write")
    g.add_edge("write", END)
    return g.compile().invoke({"q": question})["brief"]


def crewai_pipeline(question, meter):
    r = Agent(role="Researcher", goal="Answer from the pages, citing every fact",
              backstory="You never use a fact you have not read.", tools=RESEARCH_TOOLS)
    w = Agent(role="Writer", goal="Write a short brief that keeps every citation",
              backstory="You write for families, not engineers.")
    t1 = Task(description="{question}", expected_output="3-5 cited sentences", agent=r)
    t2 = Task(description="Write the brief for: {question}", expected_output="a short brief", agent=w, context=[t1])
    return str(Crew(agents=[r, w], tasks=[t1, t2], meter=meter).kickoff(inputs={"question": question}))


def code_lines(fn):
    return sum(1 for line in inspect.getsource(fn).split("\n")[1:] if line.strip() and not line.strip().startswith("#"))


def main():
    print(f"{'question':<50} {'LangGraph':>24} {'CrewAI':>24}")
    print(f"{'':<50} {'calls  tokens      Rs':>24} {'calls  tokens      Rs':>24}")
    tot = {"lg": Meter(), "crew": Meter()}
    for q in QUESTIONS:
        m1, m2 = Meter(), Meter()
        b1, b2 = langgraph_pipeline(q, m1), crewai_pipeline(q, m2)
        for k, m in (("lg", m1), ("crew", m2)):
            tot[k].add(m.calls, m.tokens_in, m.tokens_out)
        same = "same sources" if b1.split("## Sources")[1] == b2.split("## Sources")[1] else "different sources"
        print(f"{q[:49]:<50} {m1.calls:>5} {m1.tokens_in + m1.tokens_out:>7,} {m1.rs:>8.3f}"
              f"   {m2.calls:>5} {m2.tokens_in + m2.tokens_out:>7,} {m2.rs:>8.3f}   {same}")
    a, b = tot["lg"], tot["crew"]
    print(f"{'TOTAL':<50} {a.calls:>5} {a.tokens_in + a.tokens_out:>7,} {a.rs:>8.3f}   {b.calls:>5} "
          f"{b.tokens_in + b.tokens_out:>7,} {b.rs:>8.3f}")
    print(f"\nCrewAI used {(b.tokens_in + b.tokens_out) / (a.tokens_in + a.tokens_out) - 1:.0%} more tokens: every call "
          "carries the agent's role, goal and backstory.")
    print(f"Lines of code for the pipeline: LangGraph {code_lines(langgraph_pipeline)}, CrewAI {code_lines(crewai_pipeline)}.")
    print("Where you see the steps: LangGraph -> stream() shows each node and the state; "
          "CrewAI -> verbose=True prints each agent's work.")
    print(f"At 1,000 briefs a month: LangGraph Rs {a.rs / 3 * 1000:,.0f}, CrewAI Rs {b.rs / 3 * 1000:,.0f} (small model).")


if __name__ == "__main__":
    main()
