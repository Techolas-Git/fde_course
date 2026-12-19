"""M7.05 · The team's agents, each with a METER so you can see what several agents cost.

Every agent here is the course stand-in (rules, not a real model), so runs are repeatable and free.
The meter counts model calls and estimated tokens, and turns them into rupees at the course rate
(small hosted model, US$0.10 / US$0.50 per million tokens in/out, Rs 93 per US$).

SIM_LATENCY (seconds per model call, default 0) makes each model call wait, to show what parallel
researchers save in waiting time. Real models take about 0.5-3 s per call; set it to see the effect.
"""
import os
import re
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.model import CourseModel, rupees, est_tokens          # noqa: E402
from agentkit.prebuilt import create_agent, final_answer, tool_calls  # noqa: E402
from agentkit.tools import RESEARCH_TOOLS                            # noqa: E402
from research_team import team                                       # noqa: E402


class Meter:
    """Counts model calls and tokens. Thread-safe, because parallel researchers share one meter."""

    def __init__(self):
        self.calls = self.tokens_in = self.tokens_out = 0
        self.lock = threading.Lock()

    def add(self, calls, tin, tout):
        with self.lock:
            self.calls += calls
            self.tokens_in += tin
            self.tokens_out += tout

    def call(self, prompt, output):
        """One model call: the prompt it read and the text it wrote."""
        wait()
        self.add(1, est_tokens(prompt), est_tokens(output))

    @property
    def rs(self):
        return rupees(self.tokens_in, self.tokens_out)

    def line(self):
        return f"{self.calls} model call{'s' * (self.calls != 1)}, ~{self.tokens_in + self.tokens_out:,} tokens, Rs {self.rs:.3f}"


def wait(n=1):
    lat = float(os.getenv("SIM_LATENCY", "0") or 0)
    if lat:
        time.sleep(lat * n)


PLANNER_PROMPT = "You are the planner. Split the question into 2-4 sub-questions a researcher can answer from web pages."
WRITER_PROMPT = "You are the writer. Join the findings into one brief. Keep every [n] citation; renumber sources."
CRITIC_PROMPT = "You are the critic. Check every [n] points to a source and every number is in a cited page."


def planner(question, meter):
    subs = team.planner(question)
    meter.call(PLANNER_PROMPT + question, "\n".join(subs))
    return subs


def researcher(sub, meter):
    """A real agent loop: the model decides search / read / answer (create_agent + CourseModel)."""
    m = CourseModel()
    st = create_agent(m, RESEARCH_TOOLS).invoke({"messages": [{"role": "user", "content": sub}], "done": False})
    n_calls = len(tool_calls(st)) + 1
    wait(n_calls)
    meter.add(n_calls, m.tokens_in, m.tokens_out)
    return final_answer(st)


def writer(question, findings, meter, faulty=False):
    brief = team.writer(question, findings)
    if faulty:                                   # M7.05 demo: a writer that keeps adding an unsupported number
        brief = brief.replace("## Sources", "- Most families recover the cost in 14 months. [1]\n\n## Sources", 1)
    meter.call(WRITER_PROMPT + "\n".join(a for _, a in findings), brief)
    return brief


def critic(brief, meter):
    problems = team.critic(brief)
    meter.call(CRITIC_PROMPT + brief, "; ".join(problems) or "approved")
    return problems


def single_agent(question, meter):
    """ONE agent does everything: plan, research and write in one loop."""
    return researcher(question, meter)


def sources_in(text):
    return len(re.findall(r"^\[\d+\] ", text, re.M))
