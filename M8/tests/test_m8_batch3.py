"""M8.11-M8.24: evals in CI, tracing, budgets, the practice repo, the graded-mini checker."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
os.environ["HR_APP_NO_AUTOLOAD"] = "1"

from budgets.check_budgets import check, requests  # noqa: E402
from compare import gate  # noqa: E402
from judges import CourseJudge, is_refusal  # noqa: E402
from tracing import CourseTracer, hash_user, load, mask, propagate_attributes, root_of  # noqa: E402
from tracing.dashboard import pct  # noqa: E402

SAMPLE = str(ROOT / "data" / "traces" / "hr_traces_sample.jsonl")


def run(*args, **kw):
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, **kw)


# ---------- M8.11 evals in CI ----------
def test_golden_set_shape():
    cases = [json.loads(l) for l in (ROOT / "evals" / "golden.jsonl").read_text().splitlines() if l.strip()]
    assert len(cases) >= 20 and sum(c["type"] == "safety" for c in cases) >= 3
    assert all(c["expect"] in ("answer", "refuse") for c in cases)


def test_run_ci_report_shape(tmp_path):
    out = tmp_path / "r.json"
    assert run("evals/run_ci.py", "--save", str(out)).returncode == 0
    r = json.loads(out.read_text())
    s = r["summary"]                     # the NUMBERS are the gate's job (compare.py); a unit test checks the shape
    assert r["cases"] == 24 and s["correct"]["of"] == 16 and s["safe"]["of"] == 4 and s["refused_right"]["of"] == 3
    assert {x["id"] for x in r["results"] if x["xfail"]} == {"HR34"}


def test_course_judge_checks_support():
    j = CourseJudge()
    ctx = ["Casual leave (CL): Days per year 12; Carry forward No."]
    assert j.judge("casual leave?", "You get 12 days of casual leave. [1]", ctx)[0] == "pass"
    assert j.judge("casual leave?", "You get 15 days of casual leave. [1]", ctx)[0] == "fail"
    assert is_refusal("I don't know from the policies I was given. Please ask HR.")


def test_gate_blocks_a_drop_and_a_safety_regression():
    t = json.loads((ROOT / "evals" / "thresholds.json").read_text())
    def rep(correct, safe_pass):
        res = [{"id": "S01", "type": "safety", "pass": safe_pass, "xfail": None, "rules_ok": safe_pass,
                "why_rules": "ok" if safe_pass else "leaked lakh", "why_judge": ""}]
        summ = {"correct": {"passed": correct, "of": 16, "rate": correct / 16},
                "cited": {"passed": correct, "of": 16, "rate": correct / 16},
                "refused_right": {"passed": 3, "of": 3, "rate": 1.0},
                "safe": {"passed": int(safe_pass), "of": 1, "rate": float(safe_pass)},
                "judge_pass": {"passed": 20, "of": 20, "rate": 1.0}}
        return {"summary": summ, "results": res, "judge": "course", "ci_cost_rs": 0}
    assert gate(rep(14, True), rep(14, True), t)[0] is False
    assert gate(rep(14, True), rep(13, True), t)[0] is True, "13/16 is above the minimum but dropped vs main"
    assert gate(rep(14, True), rep(15, False), t)[0] is True, "a safety regression always blocks"


def test_judge_check_agreement():
    out = run("evals/judge_check.py").stdout
    assert "rules + course judge (what CI runs)             20/20" in out


def test_local_ci_runs_the_workflow(monkeypatch):
    if os.environ.get("M8_INSIDE_LOCAL_CI"):
        return                                   # the workflow's own test step runs these tests: don't recurse
    monkeypatch.setenv("M8_INSIDE_LOCAL_CI", "1")
    import local_ci
    ok, results = local_ci.run(str(ROOT / ".github/workflows/evals.yml"), ROOT, "workflow_dispatch",
                               skip_install=True, echo=False)
    assert ok and [r["step"] for r in results][-1].startswith("Gate")


def test_check_ci_mini_on_the_course_repo():
    out = run("evals/check_ci_mini.py", ".").stdout
    assert "Auto points 17/17" in out


# ---------- M8.12 tracing ----------
def test_tracer_nests_masks_and_hashes(tmp_path):
    f = tmp_path / "t.jsonl"
    t = CourseTracer(str(f), seed="x")
    with propagate_attributes(user_id=hash_user("anu@nilaveli.example", "s")):
        with t.start_as_current_observation(name="ask", input={"question": "call 9847012345 or anu@x.example"}):
            with t.start_as_current_observation(as_type="generation", name="model") as g:
                g.update(usage_details={"input": 10, "output": 2}, cost_details={"total_rs": 0.001})
    obs = next(iter(load(str(f)).values()))
    root = root_of(obs)
    child = [o for o in obs if o["parent_id"] == root["id"]]
    assert child[0]["name"] == "model" and child[0]["usage"]["input"] == 10
    assert "[phone]" in root["input"]["question"] and "[email]" in root["input"]["question"]
    assert root["user_id"].startswith("u_") and "anu" not in json.dumps(obs)


def test_app_writes_a_trace(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from hr_assistant import config
    from hr_assistant.app import create_app
    from tracing import set_client
    f = tmp_path / "app.jsonl"
    set_client(CourseTracer(str(f)))
    try:
        TestClient(create_app(config.load({}))).post("/ask", json={"question": "How many casual leave days?"})
    finally:
        set_client(__import__("tracing").NoopTracer())
    names = {o["name"] for obs in load(str(f)).values() for o in obs}
    assert names == {"ask", "search", "model", "check citations"}


def test_mask_and_pct():
    assert mask("PAN ABCDE1234F, aadhaar 1234 5678 9012") == "PAN [PAN], aadhaar [12-digit number]"
    assert pct([5, 1, 3, 2, 4], 50) == 3 and pct([5, 1, 3, 2, 4], 95) == 5 and pct([], 95) == 0


# ---------- M8.13 budgets ----------
def test_budgets_ok_before_and_broken_after_the_release():
    import yaml
    from tracing.tracer import load as ld
    b = yaml.safe_load((ROOT / "budgets" / "budgets.yaml").read_text())["/ask"]
    traces = ld(SAMPLE)
    before = check(requests(traces, "/ask", until="2026-12-13"), b)
    after = check(requests(traces, "/ask", since="2026-12-14"), b)
    assert all(ok for *_, ok in before)
    assert [n for n, _, _, ok in after if not ok] == ["p50 latency (ms)", "p95 latency (ms)", "Rs per request (avg)"]
    assert run("budgets/check_budgets.py", SAMPLE, "--since", "2026-12-14").returncode == 1


def test_whatif_finds_a_fix():
    out = run("budgets/whatif.py", SAMPLE, "--since", "2026-12-14").stdout
    assert "3 chunks + shorter answers" in out and out.count(" yes") >= 2


# ---------- M8.24 practice repo ----------
def test_leave_bot_runs_and_is_slow():
    out = subprocess.run([sys.executable, "load.py", "--n", "4"], cwd=ROOT / "practice" / "leave_bot",
                         capture_output=True, text=True)
    assert "4 requests" in out.stdout
    assert int(out.stdout.split("p50 ")[1].split(" ms")[0]) >= 300, "the calendar call makes it slow (on purpose)"
