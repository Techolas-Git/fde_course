"""CrewAI's shape, as a small course stand-in (M7.06).

    from agentkit.crew import Agent, Task, Crew, Process

Same names and arguments as real CrewAI (Agent(role, goal, backstory, tools), Task(description,
expected_output, agent, context), Crew(agents, tasks, process).kickoff(inputs=...)), so the course crews
run on either:
    USE_CREWAI=1  -> re-exports the real `crewai` classes (pip install crewai; needs a model key; VERIFY)
    otherwise     -> this stand-in (offline, repeatable, free)

How the stand-in decides: an agent WITH tools runs the agent loop (search, read, cited answer) on the task;
an agent WITHOUT tools writes: it joins the outputs of the tasks in its `context`. Every model call is
metered. Like real CrewAI, each call's prompt carries the agent's role, goal and backstory, which is
why crews use more tokens than a hand-drawn graph.
Hierarchical process: a manager agent picks who does each task and reviews each result (extra calls).
"""
import os
import re
import sys
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.model import CourseModel, est_tokens                     # noqa: E402
from agentkit.prebuilt import create_agent, final_answer, tool_calls   # noqa: E402


class Process(str, Enum):
    sequential = "sequential"
    hierarchical = "hierarchical"


@dataclass
class Agent:
    role: str
    goal: str
    backstory: str = ""
    tools: list = field(default_factory=list)
    allow_delegation: bool = False
    verbose: bool = False

    def persona(self):
        return f"You are {self.role}. Your goal: {self.goal}. {self.backstory}"


@dataclass
class Task:
    description: str
    expected_output: str
    agent: Agent = None
    context: list = field(default_factory=list)
    output: str = ""


class CrewOutput(str):
    token_usage: dict = {}


class Crew:
    def __init__(self, agents, tasks, process=Process.sequential, verbose=False, meter=None, manager_llm=None):
        self.agents, self.tasks, self.process, self.verbose = agents, tasks, process, verbose
        self.meter = meter
        self.calls = self.tokens_in = self.tokens_out = 0
        self.log = []

    def _count(self, n, tin, tout):
        self.calls += n
        self.tokens_in += tin
        self.tokens_out += tout
        if self.meter:
            self.meter.add(n, tin, tout)

    def _say(self, line):
        self.log.append(line)
        if self.verbose:
            print(line)

    def _run_task(self, task, inputs):
        desc = task.description.format(**inputs)
        agent = task.agent
        self._say(f"  [{agent.role}] task: {desc[:70]}")
        if agent.tools:
            m = CourseModel()
            msgs = [{"role": "user", "content": desc}]
            st = create_agent(m, agent.tools).invoke({"messages": msgs, "done": False})
            n = len(tool_calls(st)) + 1
            persona = est_tokens(agent.persona() + desc + task.expected_output) * n   # sent with EVERY call
            self._count(n, m.tokens_in + persona, m.tokens_out)
            out = final_answer(st)
            n_src = len(re.findall(r"^\[\d+\] ", out, re.M))
            self._say(f"  [{agent.role}] used {len(tool_calls(st))} tool calls -> answer with {n_src} source{'s' * (n_src != 1)}")
        else:
            from research_team import team
            findings = [(t.description.format(**inputs), t.output) for t in task.context]
            out = team.writer(inputs.get("question", desc), findings)
            prompt = agent.persona() + desc + task.expected_output + " ".join(t.output for t in task.context)
            self._count(1, est_tokens(prompt), est_tokens(out))
            self._say(f"  [{agent.role}] wrote {len(out.split())} words from {len(task.context)} task outputs")
        task.output = out
        return out

    def kickoff(self, inputs=None):
        inputs = inputs or {}
        out = ""
        for task in self.tasks:
            if self.process == Process.hierarchical:
                words = set(re.findall(r"[a-z]+", task.description.lower())) - {"and", "the", "for", "a", "what"}
                choice = max(self.agents, key=lambda a: len(set(re.findall(r"[a-z]+", (a.role + ' ' + a.goal).lower())) & words))
                task.agent = task.agent or choice
                self._count(1, est_tokens("Manager: pick the best agent for " + task.description + " ".join(a.persona() for a in self.agents)), 20)
                self._say(f"  [Manager] gives '{task.description.format(**inputs)[:40]}...' to {task.agent.role}")
            out = self._run_task(task, inputs)
            if self.process == Process.hierarchical:
                self._count(1, est_tokens("Manager: review this result. " + out), 30)
                self._say("  [Manager] reviewed the result: accepted")
        res = CrewOutput(out)
        res.token_usage = {"total_tokens": self.tokens_in + self.tokens_out, "successful_requests": self.calls}
        return res


if os.getenv("USE_CREWAI") == "1":                                       # pragma: no cover - VERIFY on a lab PC
    from crewai import Agent, Task, Crew, Process                        # noqa: F401,F811,E402
