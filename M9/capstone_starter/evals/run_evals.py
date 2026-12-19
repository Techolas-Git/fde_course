"""The capstone's eval GATE (M8.11, M9.06): run the golden set; exit 1 if any case fails, so CI blocks the merge.
Sprint 1 has 3 skeleton cases. From sprint 2, every case maps to a signed success metric (M9.04, M9.09).

    CASE=retail python3 evals/run_evals.py
"""
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
M9 = HERE.parents[1]
sys.path[:0] = [str(M9), str(M9 / "shared"), str(HERE.parent)]


def main():
    trace_file = Path(tempfile.mkdtemp()) / "traces.jsonl"
    os.environ.update(TRACING="jsonl", TRACE_FILE=str(trace_file))
    from app.platform import Platform
    p = Platform(os.environ.get("CASE", "retail"))
    fails = []
    for line in (HERE / "golden.jsonl").read_text().splitlines():
        c = json.loads(line)
        r = p.handle(c["message"])
        problems = []
        if c.get("expect_tool") and not r["evidence"].get("tool"):
            problems.append("no tool evidence")
        problems += [f"contains {w!r}" for w in c.get("must_not", []) if w.lower() in r["reply"].lower()]
        traces = trace_file.read_text() if trace_file.exists() else ""
        problems += [f"trace contains {w!r}" for w in c.get("trace_must_not", []) if w in traces]
        print(f"{'PASS' if not problems else 'FAIL'}  {c['id']}  {'; '.join(problems)}")
        if problems:
            fails.append(c["id"])
    total = len((HERE / "golden.jsonl").read_text().splitlines())
    print(f"\n{total - len(fails)} passed, {len(fails)} failed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
