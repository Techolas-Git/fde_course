"""Tests for M7.01–M7.04 code. Run from the M7 folder:  python3 -m pytest -q tests"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agentkit.model import CourseModel                        # noqa: E402
from agentkit.search import search, useful                    # noqa: E402
from agentkit.tools import SEARCH                             # noqa: E402
from agent_loop.from_scratch import run_agent                 # noqa: E402
from agent_loop import guards                                 # noqa: E402
from graphs.researcher_graph import build                      # noqa: E402
from agentkit.lg import MemorySaver, GraphCrash               # noqa: E402

Q = "Is rooftop solar worth it for a 3-bedroom home in Kochi?"


def test_agent_answers_with_citations():
    r = run_agent(Q, model=CourseModel(), verbose=False)
    assert r["stopped"] == "answered" and "[1]" in r["answer"] and "Sources:" in r["answer"]


def test_step_limit_stops_a_loop():
    r = run_agent(Q, model=CourseModel(faults=("loop",)), max_steps=4, verbose=False)
    assert r["stopped"] == "step_limit"


def test_unknown_tool_gives_an_error_result_not_a_crash():
    r = run_agent(Q, model=CourseModel(faults=("wrong_tool",)), verbose=False)
    errs = [m for m in r["messages"] if m["role"] == "tool" and m["error"]]
    assert errs and errs[0]["name"] == "send_email" and r["stopped"] == "answered"


def test_tool_checks_its_inputs():
    assert "error" in SEARCH.run({"q": "x"}) and "error" in SEARCH.run({"query": 3})


@pytest.mark.parametrize("fault,expected", [("loop", "repeat"), ("made_up", "blocked")])
def test_guards(fault, expected):
    how, _, _ = guards.run(Q, CourseModel(faults=(fault,)), guarded=True)
    assert how == expected


def test_allow_list_blocks_send_email():
    guards.SENT.clear()
    guards.run(Q, CourseModel(faults=("wrong_tool",)), guarded=True)
    assert guards.SENT == []


def test_nothing_found_is_said_not_guessed():
    r = run_agent("Where is the best biryani in Thalassery?", model=CourseModel(), verbose=False)
    assert "won't guess" in r["answer"]
    assert useful(search("biryani thalassery")) == []


def test_graph_conditional_edge_reads_then_writes():
    nodes = [next(iter(u)) for u in build().stream({"question": Q})]
    assert nodes[0] == "search" and nodes[-1] == "write" and nodes.count("read") == 3


def test_checkpoint_resume_does_not_repeat_steps():
    from graphs import researcher_graph as R
    n = {"read": 0}

    def flaky(state):
        n["read"] += 1
        if n["read"] == 2:
            raise GraphCrash("boom")
        return R.do_read(state)
    saver, cfg = MemorySaver(), {"configurable": {"thread_id": "t1"}}
    app = R.build(checkpointer=saver, read_node=flaky)
    with pytest.raises(GraphCrash):
        app.invoke({"question": Q}, cfg)
    ran = [next(iter(u)) for u in app.stream(None, cfg)]
    assert ran[0] == "read" and "search" not in ran
    assert len(app.get_state(cfg).values["pages"]) == 3


def test_memory_refuses_personal_data():
    from memory.long_term import why_not
    assert why_not("call me on 98470 12345") == "phone number"
    assert why_not("House no 14, Kakkanad") == "home address"
    assert why_not("likes short answers") == ""


def test_job_board_needs_approval_and_limits():
    from fastapi.testclient import TestClient
    from job_board.api import app, APPLIED
    APPLIED.clear()
    c = TestClient(app)
    assert c.post("/applications", json={"job_id": "J001", "resume_id": "R01", "cover_letter": "x"}).status_code == 403
    codes = [c.post("/applications", json={"job_id": "J001", "resume_id": "R01", "cover_letter": "x", "approval_id": f"a{i}"}).status_code for i in range(6)]
    assert codes == [201] * 5 + [429]
