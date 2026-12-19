"""M6.10 exercises (starter, professionals). Run from the M6 folder: python3 exercises/m6_10_agent.py

A1  Write 5 questions that need 2 or more searches (comparisons, "X and Y"). Run them through the Agent and
    print each trace. How many searches did each take? Was every part answered?
A2  Router: add a 'payroll' route that sends salary-date, PF, LTA and Form 12B questions to type="faq" only.
    Show one question routed each way.
A3  Budget: set budget_rs so low that a 2-part question stops half way. Show the trace and the note.
A4  Add a tool calc_trip_cost(city, days, hotel_nights) that uses the DA AND hotel limit from the policy table.
    Maths in code; the agent only finds the numbers.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "agentic"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from agent_setup import build
from ragkit.agent import Agent

MY_QUESTIONS = ["Compare the daily allowance for Mumbai and Kochi"]      # TODO: 5 of your own

if __name__ == "__main__":
    r, emb, rr = build()
    agent = Agent(r, emb, rr)
    for q in MY_QUESTIONS:
        answer, _, trace = agent.run(q)
        searches = sum(1 for k, _ in trace.steps if k == "search")
        print(f"Q: {q}  ({searches} searches, Rs {trace.cost:.4f})\n{answer}\n")
