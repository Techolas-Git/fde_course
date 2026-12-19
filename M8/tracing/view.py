"""A tiny trace viewer for the course tracer's JSONL (M8.12). Langfuse's web UI shows the same things.

    python3 tracing/view.py traces/traces.jsonl                       # one line per request
    python3 tracing/view.py FILE --user u_3f9a1c2b7d --contains leave  # one person's questions about leave
    python3 tracing/view.py FILE --slow 3000                          # requests slower than 3 s
    python3 tracing/view.py FILE --errors                             # requests that failed
    python3 tracing/view.py FILE --trace 356e45f42b6d                 # one request as a tree with a time bar
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tracing.tracer import load, root_of  # noqa: E402


def rows(traces, user=None, contains=None, slow=None, errors=False):
    out = []
    for tid, obs in traces.items():
        r = root_of(obs)
        q = (r.get("input") or {}).get("question", "")
        if user and r.get("user_id") != user:
            continue
        if contains and contains.lower() not in q.lower():
            continue
        if slow and (r["ms"] or 0) < slow:
            continue
        if errors and not any(o["level"] == "ERROR" for o in obs):
            continue
        out.append((tid, r, q))
    return out


def summary_line(tid, r, q):
    rs = (r.get("cost") or {}).get("total_rs", 0)
    refused = (r.get("output") or {}).get("refused")
    flag = "ERROR" if r["level"] == "ERROR" else ("refused" if refused else "")
    return (f"{r['start'][5:16].replace('T', ' ')}  {tid}  {r.get('user_id') or '-':<13} {r['ms']:>8.1f} ms  "
            f"Rs {rs:<7.4f} {flag:<8} {q[:44]}")


def tree(obs, width=28):
    r = root_of(obs)
    total = max(r["ms"] or 0.001, 0.001)
    kids = {}
    for o in obs:
        kids.setdefault(o["parent_id"], []).append(o)
    lines = [f"trace {r['trace_id']}  user {r.get('user_id')}  {r['start'][:19]}  "
             f"prompt {(r.get('metadata') or {}).get('prompt', '-')}  tags {','.join(r.get('tags') or [])}"]

    def walk(o, depth, last):
        bar = "█" * max(1 if (o["ms"] or 0) > 0 else 0, round((o["ms"] or 0) / total * width))
        label = o["name"] + (f" ({o['model']})" if o.get("model") else "")
        extra = ""
        if o["usage"]:
            extra += f"  {o['usage'].get('input', 0)} in / {o['usage'].get('output', 0)} out"
        if o["cost"]:
            extra += f"  Rs {o['cost'].get('total_rs', 0):.4f}"
        if o["level"] == "ERROR":
            extra += f"  ERROR {o['status_message']}"
        prefix = "" if depth == 0 else ("  " * (depth - 1) + ("└ " if last else "├ "))
        lines.append(f"{prefix + label:<34}{o['ms']:>9.1f} ms  {bar:<{width}}{extra}")
        ch = sorted(kids.get(o["id"], []), key=lambda x: x["start"])
        for i, c in enumerate(ch):
            walk(c, depth + 1, i == len(ch) - 1)
    walk(r, 0, True)
    q = (r.get("input") or {}).get("question")
    if q:
        lines.append(f"  question: {q}")
    out = r.get("output") or {}
    if out.get("answer"):
        lines.append(f"  answer:   {out['answer']}")
    for o in obs:
        if o["name"] == "search" and o.get("output"):
            lines.append("  retrieved: " + " | ".join(o["output"].get("hits", [])))
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--user")
    ap.add_argument("--contains")
    ap.add_argument("--slow", type=float)
    ap.add_argument("--errors", action="store_true")
    ap.add_argument("--trace")
    a = ap.parse_args()
    traces = load(a.file)
    if a.trace:
        print(tree(traces[a.trace]))
    else:
        found = rows(traces, a.user, a.contains, a.slow, a.errors)
        print(f"{len(found)} of {len(traces)} requests")
        for tid, r, q in found:
            print(summary_line(tid, r, q))
