"""M7.01 · An agent from scratch: tools, a history, and a step limit. No framework.

The loop:   goal -> the model decides -> act with a tool -> observe the result -> repeat, or stop with an answer

    python3 agent_loop/from_scratch.py "Is rooftop solar worth it for a 3-bedroom home in Kochi?"
    python3 agent_loop/from_scratch.py --max-steps 3 "..."        # watch the step limit stop it

Runs offline on the course stand-in model. AGENT_MODEL=claude (or openai) + a key runs the same loop on a real model.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.model import get_model, rupees                      # noqa: E402
from agentkit.tools import RESEARCH_TOOLS, as_text                # noqa: E402

STEP_LIMIT_MESSAGE = "Stopped: step limit reached before an answer. Nothing was guessed."


def run_agent(goal, model=None, tools=RESEARCH_TOOLS, max_steps=8, verbose=True):
    model = model or get_model()
    by_name = {t.name: t for t in tools}
    messages = [{"role": "user", "content": goal}]                 # the history the model sees every turn
    for step in range(1, max_steps + 1):
        decision = model.decide(messages, tools)                    # 1. THINK: the model picks the next step
        if decision["type"] == "answer":                            # 4. STOP: the model says it is done
            if verbose:
                print(f"step {step}: answer")
            return {"answer": decision["text"], "steps": step, "stopped": "answered", "messages": messages}
        name, args = decision["name"], decision["args"]
        messages.append({"role": "assistant", "tool_call": {"name": name, "args": args}})
        tool = by_name.get(name)                                    # 2. ACT: run the tool in OUR code
        out = tool.run(args) if tool else {"error": f"unknown tool {name!r}; available: {sorted(by_name)}"}
        messages.append({"role": "tool", "name": name, "content": as_text(out), "error": "error" in out})
        if verbose:                                                 # 3. OBSERVE: the result goes into the history
            shown = out.get("error") or (f"{len(out['result'])} results" if isinstance(out["result"], list) else out["result"]["title"])
            print(f"step {step}: {name}({json.dumps(args)}) -> {shown}")
    return {"answer": STEP_LIMIT_MESSAGE, "steps": max_steps, "stopped": "step_limit", "messages": messages}


if __name__ == "__main__":
    argv = sys.argv[1:]
    limit = 8
    if argv[:1] == ["--max-steps"]:
        limit, argv = int(argv[1]), argv[2:]
    goal = " ".join(argv) or "Is rooftop solar worth it for a 3-bedroom home in Kochi?"
    model = get_model()
    r = run_agent(goal, model=model, max_steps=limit)
    print("\n" + r["answer"])
    print(f"\n[{r['stopped']} after {r['steps']} steps · model {model.name} · about Rs "
          f"{rupees(model.tokens_in, model.tokens_out):.4f} at small-model prices]")
