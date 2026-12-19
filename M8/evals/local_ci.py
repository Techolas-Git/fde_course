"""Run a GitHub Actions workflow's `run:` steps on your own machine, in order, the way GitHub would (M8.11).
Rehearse your CI before you push, and see exactly which step goes red.

    python3 evals/local_ci.py .github/workflows/evals.yml                       # as a pull request into main
    python3 evals/local_ci.py .github/workflows/evals.yml --event schedule      # as the nightly run
    python3 evals/local_ci.py WORKFLOW --skip-install                            # offline: packages already installed

What it does NOT do: `uses:` steps (checkout, setup-python) are GitHub's; here your working copy and your Python
stand in for them. Secrets come from your environment (empty if unset). Only simple `if:` checks on
github.event_name are understood. For the real thing, open a pull request; for a fuller local runner, see `act`.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml


def expand(text, ctx):
    def one(m):
        expr = m.group(1).strip()
        if expr.startswith("secrets."):
            return os.environ.get(expr[8:], "")
        if expr.startswith("github."):
            return str(ctx.get(expr[7:], ""))
        return ""
    return re.sub(r"\$\{\{\s*(.*?)\s*\}\}", one, str(text))


def condition_ok(cond, ctx):
    if not cond:
        return True
    m = re.fullmatch(r"\s*github\.event_name\s*(==|!=)\s*'([\w-]+)'\s*", str(cond))
    if not m:
        return True
    return (ctx["event_name"] == m.group(2)) == (m.group(1) == "==")


def job_order(jobs):
    done, order = set(), []
    while len(order) < len(jobs):
        for name, j in jobs.items():
            needs = j.get("needs", [])
            needs = [needs] if isinstance(needs, str) else needs
            if name not in done and all(n in done for n in needs):
                order.append(name)
                done.add(name)
    return order


def run(workflow, repo=".", event="pull_request", base="main", skip_install=False, echo=True, only_output=None):
    wf = yaml.safe_load(Path(workflow).read_text())
    repo = str(Path(repo).resolve())
    runner_temp = tempfile.mkdtemp(prefix="runner-")
    summary = os.path.join(runner_temp, "step_summary.md")
    ctx = {"event_name": event, "base_ref": base if event == "pull_request" else "", "ref": "local"}
    results = []
    for job in job_order(wf["jobs"]):
        j = wf["jobs"][job]
        env = {**os.environ, **{k: expand(v, ctx) for k, v in (wf.get("env") or {}).items()},
               **{k: expand(v, ctx) for k, v in (j.get("env") or {}).items()},
               "RUNNER_TEMP": runner_temp, "GITHUB_STEP_SUMMARY": summary, "GITHUB_EVENT_NAME": event,
               "GITHUB_WORKSPACE": repo, "CI": "true", "M8_INSIDE_LOCAL_CI": "1"}
        if echo:
            print(f"job {job}")
        for st in j["steps"]:
            name = st.get("name") or st.get("uses") or st.get("run", "").split("\n")[0]
            if "uses" in st:
                if echo:
                    print(f"  ·  {name}  (GitHub's action; locally your working copy stands in)")
                continue
            if not condition_ok(st.get("if"), ctx):
                if echo:
                    print(f"  -  {name}  (skipped: if {st['if']})")
                continue
            cmd = expand(st["run"], ctx)
            if skip_install and "pip install" in cmd:
                if echo:
                    print(f"  ·  {name}  (skipped locally: packages already installed)")
                continue
            p = subprocess.run(["bash", "-eo", "pipefail", "-c", cmd], cwd=repo, env=env, capture_output=True,
                               text=True)
            out = "\n".join(l for l in (p.stdout + p.stderr).splitlines() if "HTTP Request" not in l)
            ok = p.returncode == 0
            results.append({"job": job, "step": name, "ok": ok, "output": out})
            if echo:
                print(f"  {'✓' if ok else '✗'}  {name}")
                if (only_output is None and not ok) or (only_output and only_output in name):
                    print("\n".join("       " + l for l in out.splitlines()))
            if not ok:
                if echo:
                    print(f"job {job} failed: the check goes red and later steps don't run")
                return False, results
    return True, results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("workflow")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--event", default="pull_request", choices=["pull_request", "schedule", "workflow_dispatch"])
    ap.add_argument("--base", default="main")
    ap.add_argument("--skip-install", action="store_true")
    ap.add_argument("--show", help="print the output of steps whose name contains this")
    a = ap.parse_args()
    ok, _ = run(a.workflow, a.repo, a.event, a.base, a.skip_install, only_output=a.show)
    print("RESULT:", "green (all steps passed)" if ok else "red")
    sys.exit(0 if ok else 1)
