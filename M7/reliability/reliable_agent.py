"""M7.11 · The M7.01 agent loop with the whole reliability toolkit around it, and a TRACE of every step.

    python3 reliability/reliable_agent.py            # 5 runs: healthy, search down (no saved search),
                                                     # search down (saved search), runaway loop, slow search

Around every tool call:  run budget -> run deadline -> circuit breaker -> retry (transient errors only) -> timeout
Around the run:          step / token / rupee limits, a loop detector (same call 3 times), graceful degradation.
The trace (M7.11 evals) records each step: what was called, with what, how long it took, what it cost, what happened.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit import search as S                                       # noqa: E402
from agentkit.model import CourseModel, rupees                          # noqa: E402
from agentkit.tools import Tool, READ, as_text                          # noqa: E402
from reliability.circuit_breaker import CircuitBreaker, CircuitOpen     # noqa: E402
from reliability.clock import RealClock                                 # noqa: E402
from reliability.degrade import SearchCache, DOWN_MESSAGE, label        # noqa: E402
from reliability.flaky import FlakySearch                               # noqa: E402
from reliability.limits import RunBudget, BudgetExceeded                # noqa: E402
from reliability.retry import retry, Transient                          # noqa: E402
from reliability.timeouts import call_with_timeout, RunDeadline, TimedOut  # noqa: E402

LOOP_MESSAGE = "Stopped: I was repeating the same step, so I stopped instead of guessing."


class guarded:
    """fn wrapped in: circuit breaker -> retry (transient only) -> timeout (min of its own and the run's time left).
    .log holds the retry log of the last call, so the trace can show hidden retries."""

    def __init__(self, fn, breaker, deadline, own_timeout=1.0, attempts=2):
        self.fn, self.breaker, self.deadline, self.own, self.attempts, self.log = fn, breaker, deadline, own_timeout, attempts, []

    def _once(self, *a):
        try:
            return call_with_timeout(self.fn, self.deadline.timeout_for(self.own), *a)
        except (TimedOut, TimeoutError, ConnectionError) as e:
            raise Transient(str(e)) from None

    def __call__(self, *a):
        self.log = []
        return self.breaker.call(lambda: retry(lambda: self._once(*a), attempts=self.attempts, base=0.05, cap=0.2,
                                               clock=_Sleep(), log=self.log))


class _Sleep:
    def sleep(self, s):
        time.sleep(s)


def run(goal, search_fn=None, model=None, budget=None, run_seconds=5.0, tool_timeout=1.0, breaker=None, cache=None,
        loop_limit=3):
    model = model or CourseModel()
    budget = budget or RunBudget(max_steps=8, max_rs=0.05)
    deadline = RunDeadline(run_seconds)
    breaker = breaker or CircuitBreaker("search", fail_max=2, reset_after=60, clock=RealClock())
    search_fn = search_fn or (lambda q: S.search(q, 5))
    cache = cache if cache is not None else SearchCache()
    safe_search = guarded(search_fn, breaker, deadline, own_timeout=tool_timeout)
    tools = [Tool("search", "Search the web pages.", {"query": str}, lambda query: safe_search(query)), READ]
    by_name = {t.name: t for t in tools}
    messages, trace, seen, degraded = [{"role": "user", "content": goal}], [], {}, None
    t_start, last_rs = time.perf_counter(), 0.0

    def finish(answer, stopped):
        return {"answer": answer, "stopped": stopped, "trace": trace, "budget": budget.line(), "breaker": breaker.state,
                "seconds": round(time.perf_counter() - t_start, 2), "rs": budget.rs, "messages": messages}

    while True:
        before = (model.tokens_in, model.tokens_out)
        try:
            # estimate the NEXT step from the last one (+20%): the history grows, so each step costs more
            budget.check(next_rs=max(0.0015, last_rs * 1.2), next_tokens=1500)
            deadline.timeout_for(1.0)
        except (BudgetExceeded, TimedOut) as e:
            return finish(f"Stopped: {e}. Nothing was guessed.", "limit")
        decision = model.decide(messages, tools)
        tin, tout = model.tokens_in - before[0], model.tokens_out - before[1]
        last_rs = rupees(tin, tout)
        budget.record(rs=last_rs, tokens=tin + tout)
        if decision["type"] == "answer":
            trace.append({"step": budget.steps, "kind": "answer", "rs": round(rupees(tin, tout), 5)})
            text = decision["text"]
            return finish(label(text, degraded) if degraded else text, "answered")
        name, args = decision["name"], decision["args"]
        key = name + json.dumps(args, sort_keys=True)
        seen[key] = seen.get(key, 0) + 1
        if loop_limit and seen[key] >= loop_limit:
            trace.append({"step": budget.steps, "kind": "tool", "tool": name, "args": args, "ok": False, "note": "loop"})
            return finish(LOOP_MESSAGE, "loop")
        messages.append({"role": "assistant", "tool_call": {"name": name, "args": args}})
        t0 = time.perf_counter()
        tool = by_name.get(name)
        out = tool.run(args) if tool else {"error": f"unknown tool {name!r}"}
        ms = (time.perf_counter() - t0) * 1000
        if name == "search" and "error" in out:
            saved = cache.get(args.get("query", ""))
            if breaker.state == "open":                                      # broken service: stop calling it
                if saved:                                                    # degrade: use the saved search
                    out, degraded = {"result": saved["results"]}, saved["saved"]
                else:
                    trace.append({"step": budget.steps, "kind": "tool", "tool": name, "args": args, "ok": False,
                                  "ms": round(ms), "note": "breaker open: " + out["error"][:40]})
                    return finish(DOWN_MESSAGE, "degraded")
                trace.append({"step": budget.steps, "kind": "tool", "tool": name, "args": args, "ok": False,
                              "ms": round(ms), "note": f"breaker open -> saved search from {degraded}"})
                messages.append({"role": "tool", "name": name, "content": as_text(out), "error": False})
                continue
        elif name == "search":
            cache.put(args["query"], out["result"])
            if len(safe_search.log) > 1:
                out_note = f"ok after {len(safe_search.log)} tries"
                trace.append({"step": budget.steps, "kind": "tool", "tool": name, "args": args, "ok": True,
                              "ms": round(ms), "rs": round(rupees(tin, tout), 5), "note": out_note, "retries": len(safe_search.log) - 1})
                messages.append({"role": "tool", "name": name, "content": as_text(out), "error": False})
                continue
        trace.append({"step": budget.steps, "kind": "tool", "tool": name, "args": args, "ok": "error" not in out,
                      "ms": round(ms), "rs": round(rupees(tin, tout), 5), "note": out.get("error", "")[:60]})
        messages.append({"role": "tool", "name": name, "content": as_text(out), "error": "error" in out})


def show(title, r):
    print(f"== {title}")
    for s in r["trace"]:
        if s["kind"] == "tool":
            arg = str(next(iter(s["args"].values()), ""))
            arg = arg if len(arg) < 26 else arg[:23] + "..."
            print(f"   step {s['step']}: {s['tool']}({arg!r}) -> {'ok' if s['ok'] else 'FAILED':<6} {s.get('ms', 0):>4} ms  {s.get('note', '')}")
        else:
            print(f"   step {s['step']}: answer")
    first = r["answer"].splitlines()[0]
    print(f"   -> {r['stopped']}: {first[:110]}")
    print(f"   {r['budget']} · {r['seconds']} s · breaker {r['breaker']}\n")


if __name__ == "__main__":
    import tempfile
    q = "Is rooftop solar worth it for a 3-bedroom home in Kochi?"
    tmp = Path(tempfile.mkdtemp())
    empty, warm = SearchCache(tmp / "empty.json"), SearchCache(tmp / "warm.json")
    show("1. healthy", run(q, cache=warm))                                     # also saves the search for later
    show("2. search DOWN, nothing saved", run(q, FlakySearch("down"), cache=empty))
    show("3. search DOWN, a saved search exists", run(q, FlakySearch("down"), cache=warm))
    show("4a. runaway loop: the loop detector stops it", run(q, model=CourseModel(faults={"loop"}),
                                                            cache=SearchCache(tmp / "c4a.json")))
    show("4b. runaway loop, no loop detector: the Rs budget stops it", run(q, model=CourseModel(faults={"loop"}),
                                                            cache=SearchCache(tmp / "c4b.json"), loop_limit=None))
    show("5. search SLOW (0.5 s a call; tool timeout 0.2 s; whole run 1.5 s)",
         run(q, FlakySearch("slow", 0.5), cache=SearchCache(tmp / "c5.json"), run_seconds=1.5, tool_timeout=0.2))
