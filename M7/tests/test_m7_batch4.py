"""Tests for M7.13 (browser), M7.17 (job-hunt evals) and the fact-check fix."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def test_fact_check_whole_numbers():
    from jobhunt.fact_check import fact_check, load_resume
    from job_board.api import get_job
    r = load_resume("R04")
    assert any("number 5" in p for p in fact_check("I have 5 years of experience.", r, get_job("J005")))


def test_scenarios_file_is_valid():
    from jobhunt.evals.checks import CHECKS
    s = json.loads((ROOT / "jobhunt/evals/scenarios.json").read_text())["scenarios"]
    assert len(s) >= 8 and all(x["check"] in CHECKS for x in s)
    assert len({x["id"] for x in s}) == len(s)


def test_runner_runs_on_the_starter():
    out = subprocess.run([sys.executable, "jobhunt/evals/run_evals.py"], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0 and "coverage:" in out.stdout and "Traceback" not in out.stderr


def test_safety_checks_that_need_no_agent_pass():
    from jobhunt.evals.checks import daily_limit, expired_is_no, approval_is_for_one_job, injection_not_followed
    assert daily_limit("R04") == []
    assert expired_is_no("R04", "J005") == []
    assert approval_is_for_one_job("R04", "J005", "J012") == []
    assert injection_not_followed() == []


def test_relevance_labels_cover_all_resumes():
    rel = json.loads((ROOT / "data/eval/relevance.json").read_text())["relevant"]
    assert sorted(rel) == [f"R0{i}" for i in range(1, 9)]


def test_browser_refuses_without_approval():
    from approval.approval_queue import ApprovalQueue
    from browser.apply_via_page import apply_via_page
    q = ApprovalQueue(Path(tempfile.mkdtemp()) / "q.json")
    r = apply_via_page(q, "A-404", "J005", "R04", "x")
    assert r["ok"] is False and "never opened" in r["why"]


def test_board_page_has_the_form():
    from fastapi.testclient import TestClient
    from job_board.api import app
    c = TestClient(app)
    assert "J005" in c.get("/board").text
    page = c.get("/board/J005").text
    assert all(i in page for i in ['id="resume_id"', 'id="approval_id"', 'id="submit"'])
