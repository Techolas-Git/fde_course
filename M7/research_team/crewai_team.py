"""M7.06 · The research team as a CrewAI crew: roles, goals, backstories and tasks.

    python3 research_team/crewai_team.py                    # sequential process
    python3 research_team/crewai_team.py hierarchical       # a manager agent hands out the tasks
    USE_CREWAI=1 python3 research_team/crewai_team.py       # real CrewAI (pip install crewai; key; VERIFY)

With real CrewAI, the search tools become CrewAI tools (from crewai.tools import tool), and the model comes
from the `llm=` argument or the OPENAI_API_KEY / ANTHROPIC_API_KEY in your environment.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.crew import Agent, Task, Crew, Process     # noqa: E402
from agentkit.tools import RESEARCH_TOOLS                 # noqa: E402

QUESTION = "Should a Kochi family go for rooftop solar and an electric scooter?"


def make_crew(process=Process.sequential, verbose=True):
    solar = Agent(role="Solar researcher",
                  goal="Find what rooftop solar costs and saves for a Kerala family, with sources",
                  backstory="You read only the pages you are given and cite every fact.",
                  tools=RESEARCH_TOOLS)
    ev = Agent(role="EV researcher",
               goal="Find what an electric scooter costs and saves on a daily commute, with sources",
               backstory="You read only the pages you are given and cite every fact.",
               tools=RESEARCH_TOOLS)
    writer = Agent(role="Brief writer",
                   goal="Write a short brief a family can act on, keeping every citation",
                   backstory="You write plain English for people who are not engineers.")
    t1 = Task(description="rooftop solar: cost and savings", expected_output="3-5 cited sentences",
              agent=solar if process == Process.sequential else None)
    t2 = Task(description="electric scooter: cost and savings", expected_output="3-5 cited sentences",
              agent=ev if process == Process.sequential else None)
    t3 = Task(description="Write the brief for: {question}", expected_output="a brief with findings and sources",
              agent=writer if process == Process.sequential else None, context=[t1, t2])
    return Crew(agents=[solar, ev, writer], tasks=[t1, t2, t3], process=process, verbose=verbose)


if __name__ == "__main__":
    process = Process.hierarchical if sys.argv[1:] == ["hierarchical"] else Process.sequential
    print(f"CREW ({process.value} process)")
    crew = make_crew(process)
    result = crew.kickoff(inputs={"question": QUESTION})
    print("\n" + result)
    u = result.token_usage
    print(f"\nModel calls: {u['successful_requests']}, tokens: ~{u['total_tokens']:,}")
