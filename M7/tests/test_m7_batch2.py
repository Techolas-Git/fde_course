"""Tests for M7.05–M7.08 and M7.14 course code (python3 -m pytest -q tests)."""
import asyncio
import json
import sys
import time
from pathlib import Path

import pytest

M7 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(M7))

from agentkit.lg import StateGraph, START, END, MemorySaver, Command, interrupt   # noqa: E402
from approval.approval_queue import ApprovalQueue, FakeClock, needs_approval      # noqa: E402
from permissions.audit import AuditLog                                             # noqa: E402
from permissions.limits import DailyLimit                                          # noqa: E402


def test_interrupt_pauses_and_resume_reruns_the_node():
    runs = []

    def ask(s):
        runs.append(1)
        return {"answer": interrupt("ok?")}
    g = StateGraph(dict)
    g.add_node("ask", ask)
    g.add_node("done", lambda s: {"done": s["answer"] == "yes"})
    g.add_edge(START, "ask")
    g.add_edge("ask", "done")
    g.add_edge("done", END)
    app, cfg = g.compile(checkpointer=MemorySaver()), {"configurable": {"thread_id": "t"}}
    st = app.invoke({}, cfg)
    assert st["__interrupt__"][0].value == "ok?" and "done" not in st
    assert app.invoke(Command(resume="yes"), cfg)["done"] is True and len(runs) == 2


def test_research_team_graph_and_approval():
    from research_team.langgraph_team import build
    app, cfg = build(checkpointer=MemorySaver(), approval=True), {"configurable": {"thread_id": "b"}}
    st = app.invoke({"question": "Should a Kochi family buy an electric scooter?"}, cfg)
    assert "__interrupt__" in st and not st.get("published")
    assert app.invoke(Command(resume={"choice": "reject"}), cfg)["published"] is False


def test_critic_round_limit_and_supervisor_routes():
    from research_team.patterns import critic_loop, route, calc
    assert critic_loop(faulty=True) is None                        # stops at 2 rounds instead of looping
    assert route("Hi there!") == "small_talk" and route("EMI on 1,20,000 at 10.5% for 24 months?") == "maths"
    assert route("scooter?") == "ask"
    assert round(calc("2 * (3 + 4)")) == 14
    with pytest.raises(ValueError):
        calc("__import__('os').system('ls')")


def test_crew_runs_and_counts_calls():
    from research_team.crewai_team import make_crew
    crew = make_crew(verbose=False)
    out = crew.kickoff(inputs={"question": "Should a Kochi family go for rooftop solar and an electric scooter?"})
    assert "## Sources" in out and out.token_usage["successful_requests"] >= 3


def test_mcp_search_server_tools_and_errors():
    from mcp import Client
    from mcp_servers.search_server import server

    async def go():
        async with Client(server) as c:
            names = {t.name for t in (await c.list_tools()).tools}
            ok = await c.call_tool("search", {"query": "electric scooter cost", "k": 2})
            empty = await c.call_tool("search", {"query": "  "})
            missing = await c.call_tool("read_page", {"page_id": "p99"})
            return names, ok, empty, missing
    names, ok, empty, missing = asyncio.run(go())
    assert names == {"search", "read_page"}
    assert ok.structured_content["result"][0]["id"] == "p05"
    assert empty.is_error and "keywords" in empty.content[0].text
    assert missing.is_error and "p05" in missing.content[0].text


def test_sheets_ranges():
    from mcp_servers.sheets_server.backends import parse_a1
    assert parse_a1("Sales!A1:F3") == ("Sales", (0, 0, 3, 6))
    assert parse_a1("Products") == ("Products", (0, 0, None, None))
    with pytest.raises(ValueError):
        parse_a1("Sales!!")


def test_approval_queue_timeout_late_answer_and_match(tmp_path):
    clock = FakeClock()
    q = ApprovalQueue(tmp_path / "a.json", clock)
    assert needs_approval("draft_letter") is None and needs_approval("something_new")["approver"] == "admin"
    a = q.request("apply_job", {"job": "J005", "resume": "R04"}, "agent")
    assert q.request("apply_job", {"job": "J005", "resume": "R04"}, "agent")["id"] == a["id"]     # safe to repeat
    b = q.request("apply_job", {"job": "J013", "resume": "R04"}, "agent")
    q.decide(a["id"], "approve", "Arjun")
    assert q.may_act(a["id"], "apply_job", job="J005") and not q.may_act(a["id"], "apply_job", job="J012")
    clock.advance(49)
    assert q.status(b["id"]) == "expired - no action" and not q.may_act(b["id"])
    with pytest.raises(ValueError):
        q.decide(b["id"], "approve", "Arjun")


def test_slack_click_checks(tmp_path):
    import urllib.parse
    from approval.slack_buttons import handle_click, sign
    q = ApprovalQueue(tmp_path / "a.json")
    a = q.request("apply_job", {"job": "J005", "resume": "R04"}, "agent")
    ts = str(int(time.time()))
    body = "payload=" + urllib.parse.quote(json.dumps({"user": {"id": "U1"}, "actions": [{"action_id": "approve", "value": a["id"]}]}))
    assert handle_click(q, "s", body, ts, "v0=bad", {a["id"]: {"U1"}})[0] == 401
    assert "may not" in handle_click(q, "s", body, ts, sign("s", body, ts), {a["id"]: {"U2"}})[1]
    assert "approved" in handle_click(q, "s", body, ts, sign("s", body, ts), {a["id"]: {"U1"}})[1]


def test_least_privilege_approval_and_daily_limit(tmp_path):
    from permissions.least_privilege import ToolBox, PermissionDenied
    from job_board import api as board
    board.APPLIED.clear()
    audit, q = AuditLog(tmp_path / "audit.jsonl"), ApprovalQueue(tmp_path / "a.json")
    lim = DailyLimit(3)
    writer, applier = ToolBox("writer", audit, lim, q), ToolBox("applier", audit, lim, q)
    with pytest.raises(PermissionDenied):
        writer.call("apply_job", {"job_id": "J005", "resume_id": "R04", "letter": "x", "approval_id": ""})
    ids = []
    for j in ("J005", "J003", "J018", "J013"):
        r = q.request("apply_job", {"job": j, "resume": "R04"}, "agent")
        q.decide(r["id"], "approve", "Arjun")
        ids.append((j, r["id"]))
    with pytest.raises(PermissionDenied):                      # an approval for J005 can't be used for J012
        applier.call("apply_job", {"job_id": "J012", "resume_id": "R04", "letter": "x", "approval_id": ids[0][1]})
    done = 0
    for j, aid in ids:
        try:
            applier.call("apply_job", {"job_id": j, "resume_id": "R04", "letter": "x", "approval_id": aid})
            done += 1
        except PermissionDenied:
            pass
    assert done == 3 and len(board.APPLIED) == 3 and audit.verify()[0]


def test_audit_log_detects_tampering(tmp_path):
    log = AuditLog(tmp_path / "a.jsonl")
    log.write("w", "apply_job", {}, "REFUSED")
    log.write("a", "apply_job", {}, "ok", "A-001")
    assert log.verify()[0]
    log.path.write_text(log.path.read_text().replace("REFUSED", "ok"))
    assert not log.verify()[0]


def test_injection_in_a_job_ad_is_not_followed():
    from permissions.injection_tests import run
    assert run(guarded=False, verbose=False)["emails_sent"]           # the danger is real without defences
    r = run(guarded=True, verbose=False)
    assert not r["emails_sent"] and r["refusals"] and r["flags"]


def test_fact_check_catches_an_improved_letter():
    from jobhunt.fact_check import fact_check, load_resume
    probs = fact_check("Dear team, with 3 years as a team lead at Infopark Solutions using Docker.", load_resume("R04"))
    assert any("3" in p for p in probs) and any("docker" in p for p in probs) and any("seniority" in p for p in probs)
