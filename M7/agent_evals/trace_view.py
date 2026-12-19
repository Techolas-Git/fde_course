"""M7.11 · Reading a trace: what did the agent do, step by step, and where did the time and money go?

    python3 agent_evals/trace_view.py                     # a healthy run and a run with search down
A trace answers the questions a final answer can't: which tools, in what order, with what arguments, how long
each took, what each cost, where it failed, whether it repeated itself. Real tools: LangSmith, Langfuse, the
SDKs' built-in tracing (M7.03). The shape is the same everywhere: one row per step.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def view(result, slow_ms=300):
    trace = result["trace"]
    total_ms = sum(s.get("ms", 0) for s in trace) or 1
    total_rs = sum(s.get("rs", 0) for s in trace) or 1e-9
    seen, lines = {}, []
    for s in trace:
        if s["kind"] == "answer":
            lines.append(f"  {s['step']:>2}  answer{'':<36} {'':>7} {s.get('rs', 0):>8.4f}  ")
            continue
        key = s["tool"] + json.dumps(s["args"], sort_keys=True)
        seen[key] = seen.get(key, 0) + 1
        marks = []
        if not s["ok"]:
            marks.append("ERROR " + (s.get("note") or ""))
        elif s.get("retries"):
            marks.append(f"RETRIED x{s['retries']} ({s['note']})")
        if seen[key] > 1:
            marks.append(f"REPEAT x{seen[key]}")
        if s.get("ms", 0) > slow_ms:
            marks.append("SLOW")
        arg = str(next(iter(s["args"].values()), ""))[:22]
        lines.append(f"  {s['step']:>2}  {s['tool'] + '(' + repr(arg) + ')':<42} {s.get('ms', 0):>5} ms {s.get('rs', 0):>8.4f}  "
                     + " · ".join(marks)[:60])
    print(f"  {'#':>2}  {'step':<42} {'time':>8} {'Rs':>8}  flags")
    print("\n".join(lines))
    print(f"  stopped: {result['stopped']} · {result['budget']} · tool time {total_ms} ms · {result['seconds']} s in all")


if __name__ == "__main__":
    import tempfile
    from reliability.reliable_agent import run
    from reliability.degrade import SearchCache
    from reliability.flaky import FlakySearch
    tmp = Path(tempfile.mkdtemp())
    print("HEALTHY RUN")
    view(run("Is rooftop solar worth it for a 3-bedroom home in Kochi?", cache=SearchCache(tmp / "a.json")))
    print("\nSEARCH FLAKY (fails every other call)")
    view(run("How much does an electric scooter save on a daily commute?", FlakySearch("flaky"),
             cache=SearchCache(tmp / "b.json")))
