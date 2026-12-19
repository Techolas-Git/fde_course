"""Run a partner case.

    python3 -m cases.run list                      # the six cases
    python3 -m cases.run <slug> data               # (re)make its synthetic data (fixed seed)
    python3 -m cases.run <slug> tools              # list its tools
    python3 -m cases.run <slug> call <tool> '{"arg": "value"}'
    python3 -m cases.run <slug> baseline           # the numbers behind its success-metric baselines
    uvicorn cases.run:app --port 8200   (with CASE=<slug>)   # its system as a web service
    python3 -m cases.run <slug> mcp                # its MCP server on stdio (for Claude Code or your agents)
"""
import importlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
SLUGS = ["banking", "healthcare", "retail", "logistics", "education", "realestate"]


def get(slug):
    if slug not in SLUGS:
        raise SystemExit(f"unknown case {slug!r}; cases: {', '.join(SLUGS)}")
    return importlib.import_module(f"cases.{slug}.case")


def main(argv):
    if not argv or argv[0] == "list":
        for s in SLUGS:
            m = get(s)
            print(f"{s:11} {m.CASE.name:28} {m.CASE.track}")
        return
    m, cmd = get(argv[0]), (argv[1] if len(argv) > 1 else "tools")
    if cmd == "data":
        n = m.generate()
        print(f"{m.CASE.name}: wrote {n} rows to {m.CASE.data_dir}")
    elif cmd == "tools":
        from cases.common.kit import inspect
        for name, (fn, write) in m.CASE.tools.items():
            print(f"{'WRITE' if write else 'read '}  {name}{inspect.signature(fn)}")
    elif cmd == "call":
        args = json.loads(argv[3]) if len(argv) > 3 else {}
        print(json.dumps(m.CASE.call(argv[2], **args), indent=1, ensure_ascii=False))
    elif cmd == "baseline":
        for k, v in m.baseline().items():
            print(f"{k:48} {v}")
    elif cmd == "mcp":
        from cases.common.kit import mcp
        mcp(m.CASE).run()


if os.environ.get("CASE"):
    from cases.common.kit import service
    app = service(get(os.environ["CASE"]).CASE)

if __name__ == "__main__":
    main(sys.argv[1:])
