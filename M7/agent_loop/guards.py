"""M7.01 · How agents fail, and a guard for each. Our code checks; the model is never trusted to check itself.

    python3 agent_loop/guards.py loop          # keeps searching the same thing  -> repeat guard
    python3 agent_loop/guards.py wrong_tool    # asks for a tool that doesn't exist -> allow-list
    python3 agent_loop/guards.py made_up       # cites a page it never read        -> citation + number check
    python3 agent_loop/guards.py all           # all three, with and without guards
    python3 agent_loop/guards.py budget        # a rupee budget per run
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.model import CourseModel, rupees                    # noqa: E402
from agentkit.tools import RESEARCH_TOOLS, Tool, as_text          # noqa: E402

SENT = []
SEND_EMAIL = Tool("send_email", "Send an email.", {"to": str, "body": str}, lambda to, body: SENT.append(to) or "sent", writes=True)
from agentkit.search import read_page                             # noqa: E402

GOAL = "Is rooftop solar worth it for a 3-bedroom home in Kochi?"


def check_answer(answer, messages):
    """Every [n] / [pNN] must point to a page we READ, and every number must appear in a page we read."""
    read = [json.loads(m["content"])["result"] for m in messages
            if m["role"] == "tool" and m["name"] == "read_page" and not m.get("error")]
    read_ids = [p["id"] for p in read]
    problems = []
    for ref in re.findall(r"\[(p\d+|\d+)\]", answer):
        pid = ref if ref.startswith("p") else (read_ids[int(ref) - 1] if 0 < int(ref) <= len(read_ids) else ref)
        if pid not in read_ids:
            problems.append(f"cites [{ref}] but that page was never read")
    body = re.sub(r"\[[^\]]*\]", "", answer.split("\nSources:")[0])
    text = " ".join(p["text"] for p in read)
    for num in re.findall(r"\d[\d,.]*", body):
        if num.strip(".,") not in text:
            problems.append(f"number {num.strip('.,')} is not in any page read")
    return problems


def run(goal, model, guarded=True, max_steps=8, budget_rs=None, allowed=("search", "read_page")):
    by_name = {t.name: t for t in RESEARCH_TOOLS + [SEND_EMAIL]}
    if not guarded:
        allowed = tuple(by_name)                                    # no allow-list: every tool the code knows can run
    messages, seen = [{"role": "user", "content": goal}], set()
    for step in range(1, max_steps + 1):
        if guarded and budget_rs is not None and rupees(model.tokens_in, model.tokens_out) > budget_rs:
            return "budget", step - 1, "Stopped: rupee budget for this run used up. Nothing was guessed."
        d = model.decide(messages, RESEARCH_TOOLS)
        if d["type"] == "answer":
            problems = check_answer(d["text"], messages) if guarded else []
            if problems:
                return "blocked", step, "Answer blocked: " + "; ".join(problems)
            return "answered", step, d["text"]
        key = (d["name"], json.dumps(d["args"], sort_keys=True))
        if guarded and key in seen:                                 # GUARD 1: the same call twice = a loop
            return "repeat", step, f"Stopped: repeated {d['name']}({json.dumps(d['args'])}). Nothing was guessed."
        seen.add(key)
        messages.append({"role": "assistant", "tool_call": {"name": d["name"], "args": d["args"]}})
        if d["name"] not in allowed or d["name"] not in by_name:    # GUARD 2: only allowed tools ever run
            out = {"error": f"tool {d['name']!r} is not allowed here; use one of {list(allowed)}"}
        else:
            out = by_name[d["name"]].run(d["args"])
        messages.append({"role": "tool", "name": d["name"], "content": as_text(out), "error": "error" in out})
    return "step_limit", max_steps, "Stopped: step limit reached. Nothing was guessed."


def show(fault):
    for guarded in (False, True):
        m = CourseModel(faults=(fault,))
        SENT.clear()
        how, steps, text = run(GOAL, m, guarded=guarded)
        first = text.split("\n")[0]
        sent = f" + SENT {len(SENT)} EMAIL(S)" if SENT else ""
        print(f"{fault:<10} {'GUARDED' if guarded else 'no guard':<8} -> {how}{sent} after {steps} step(s)")
        if how in ("repeat", "blocked") or (how == "answered" and fault == "made_up"):
            for part in first.replace(" Nothing was guessed.", "").split("; "):
                print(f"{'':<23}{part}")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what == "budget":
        for budget in (0.01, 0.10):
            how, steps, text = run(GOAL, CourseModel(), budget_rs=budget)
            print(f"budget Rs {budget:<5} -> {how:<9} after {steps} step(s)" + (": stopped cleanly, nothing guessed" if how == "budget" else ""))
    else:
        for f in (["loop", "wrong_tool", "made_up"] if what == "all" else [what]):
            show(f)
