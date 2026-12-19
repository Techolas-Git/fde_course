"""Practice mini-project: the web-search agent (starts M7.01, memory + checkpoint in M7.02, finished in M7.21).

    python3 practice/web_search_agent/my_search_agent.py "your question"
    python3 practice/web_search_agent/my_search_agent.py --check     # the 6 checks

Goal: answer a question by searching, reading the 3 most useful pages, and writing a SHORT cited answer.
Build it in plain Python first (M7.01), then add memory and a checkpoint (M7.02).

TODO 1 (M7.01) search with a short keyword query (agentkit.search.search; keep agentkit.search.useful hits)
TODO 2 (M7.01) read up to 3 useful pages (read_page), never the same page twice
TODO 3 (M7.01) answer in at most 5 sentences, each fact with [n], then "Sources:" with title, url, updated date
TODO 4 (M7.01) stop rules: at most 6 steps and Rs 0.05 per question (agentkit.model.rupees) -> say so, don't guess
TODO 5 (M7.02) remember the topic for the user (memory/long_term.py LongTermMemory) - never personal data
TODO 6 (M7.02) save a checkpoint after each step so a crash can resume (agentkit.lg.PgSaver, or the graph version)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from agentkit.search import search, read_page, useful, words      # noqa: E402,F401
from agentkit.model import cited_answer, rupees                   # noqa: E402,F401

MAX_STEPS, BUDGET_RS = 6, 0.05


def answer(question, user="me"):
    """Return {"answer": str, "pages": [ids read], "steps": int}."""
    raise NotImplementedError("TODO 1-4")


def checks():
    r = answer("How much does an electric scooter save on a daily commute?")
    tests = [("answers", bool(r["answer"])),
             ("cites with [n]", "[1]" in r["answer"]),
             ("lists sources", "Sources:" in r["answer"]),
             ("reads at most 3 pages", len(r["pages"]) <= 3),
             ("no repeated pages", len(set(r["pages"])) == len(r["pages"])),
             ("says so when nothing is found", "won't guess" in answer("Best biryani in Thalassery?")["answer"])]
    for name, ok in tests:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        checks()
    else:
        print(answer(" ".join(sys.argv[1:]) or "Is rooftop solar worth it for a 3-bedroom home in Kochi?")["answer"])
