"""M6.10 demo: multi-step (agentic) retrieval with a router, stopping rules, a rupee budget and maths in code.

    python3 agentic/agent_demo.py             # 5 questions, each with its trace
    python3 agentic/agent_demo.py runaway     # a question with no answer: the step limit stops the loop
    python3 agentic/agent_demo.py maths       # why the LLM must not add up the allowance
"""
import sys
from agent_setup import build
from ragkit.agent import Agent, calc_daily_allowance
from ragkit.access import load_users

QS = ["Compare leave rules for probation vs permanent staff",
      "I'm going to Bengaluru for 3 days and a half day. How much DA do I get?",
      "hi",
      "veettil ninnu pani cheyyamo, aazhchayil ethra divasam?",
      "How much does a full meal cost in the Kakkanad canteen?"]


def show(agent, q):
    answer, parts, trace = agent.run(q)
    print(f"Q: {q}")
    for kind, detail in trace.steps:
        print(f"   {kind:9s} {detail}")
    print(f"   cost     {trace.tokens_in:,} tokens in, {trace.tokens_out:,} out = Rs {trace.cost:.4f}")
    print("A: " + answer.replace("\n", "\n   ") + "\n")


def main():
    r, emb, rr = build()
    agent = Agent(r, emb, rr, user=load_users()["anu"])
    for q in QS:
        show(agent, q)


def runaway():
    r, emb, rr = build()
    q = "What is the company's policy on bringing pets to the office?"
    print("max_steps=2: the agent rewrites and searches again while the evidence is weak, then stops.\n")
    show(Agent(r, emb, rr, user=load_users()["anu"], max_steps=2), q)
    print("Without a limit, a real model can keep 'trying one more search' many times on a question like this.")


def maths():
    r, emb, rr = build()
    travel = [c for c in r.chunks if c["doc"].startswith("travel") and c["section_no"] == 2][0]
    print(calc_daily_allowance(travel["text"], "Bengaluru", 3, 1), "<- code: (class, rate, total)")
    print("\nSame question to a model asked to 'add it up' (a typical wrong reply, written by hand for the slide):")
    print('   "3 days at Rs 2,500 plus a half day is Rs 8,500."   (wrong: 3 x 2,500 + 1,250 = 8,750)')
    print("Let the model find the rate and the days; let code do the arithmetic.")


if __name__ == "__main__":
    {"runaway": runaway, "maths": maths}.get(sys.argv[1] if sys.argv[1:] else "", main)()
