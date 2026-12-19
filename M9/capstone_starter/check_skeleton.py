"""M9.06 sprint 1: is your walking skeleton really end to end? Prints PASS or TODO for each item.

    CASE=retail python3 capstone_starter/check_skeleton.py              # this starter
    CASE=retail python3 capstone_starter/check_skeleton.py --root ../my-team-repo   # your team's repo

PASS here is the minimum for mentor review 1. It does not check deployment: show your live URL's /ready to
your mentor (M8.02).
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
M9 = HERE.parent
SECRET = re.compile(r"(sk-[A-Za-z0-9]{20}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30}|-----BEGIN|ghp_[A-Za-z0-9]{30})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(HERE))
    root = Path(ap.parse_args().root).resolve()
    slug = os.environ.get("CASE", "retail")
    res = []
    df = root / "Dockerfile"
    dtxt = df.read_text() if df.exists() else ""
    res.append(("Dockerfile: pinned base, non-root user, healthcheck", bool(re.search(r"FROM \S+:\d", dtxt)) and "USER " in dtxt and "HEALTHCHECK" in dtxt and ":latest" not in dtxt))
    ci = list((root / ".github" / "workflows").glob("*.yml")) if (root / ".github").exists() else []
    res.append(("CI workflow runs tests AND the eval gate on pull requests", any("pull_request" in f.read_text() and "eval" in f.read_text() for f in ci)))
    leaked = [str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and p.name != "check_skeleton.py" and p.suffix in (".py", ".md", ".yml", ".txt", ".json", ".env", "")
              and SECRET.search(p.read_text(errors="ignore"))]
    res.append(("no secrets in the repo", not leaked))
    sys.path[:0] = [str(M9), str(M9 / "shared"), str(root)]
    trace = Path(tempfile.mkdtemp()) / "t.jsonl"
    os.environ.update(TRACING="jsonl", TRACE_FILE=str(trace))
    try:
        from fastapi.testclient import TestClient
        from app.main import app
        c = TestClient(app)
        res.append(("/health answers", c.get("/health").status_code == 200))
        r = c.get("/ready")
        res.append(("/ready reaches the partner's system (MCP tools listed)", r.status_code == 200 and r.json().get("tools", 0) > 0))
        a = c.post("/ask", json={"message": "What does the system show? my number 9847012345"}).json()
        res.append(("one request end to end, with evidence from a partner tool", bool(a.get("evidence", {}).get("tool"))))
        t = trace.read_text() if trace.exists() else ""
        res.append(("the request is traced, with personal data masked", bool(t) and "9847012345" not in t))
    except Exception as e:  # noqa: BLE001
        res.append((f"app imports and runs ({type(e).__name__}: {e})", False))
    gate = subprocess.run([sys.executable, str(root / "evals" / "run_evals.py")], capture_output=True, text=True, env={**os.environ, "CASE": slug})
    res.append(("eval gate runs and passes (exit 0)", gate.returncode == 0))
    for name, ok in res:
        print(f"{'PASS' if ok else 'TODO'}  {name}")
    print(f"\n{sum(ok for _, ok in res)}/{len(res)} for case {slug}")
    sys.exit(0 if all(ok for _, ok in res) else 1)


if __name__ == "__main__":
    main()
