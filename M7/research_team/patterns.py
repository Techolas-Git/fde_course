"""M7.05 · Four multi-agent patterns, run on course data, with what each one costs.

    python3 research_team/patterns.py one-vs-team    # one agent vs a team on the same question
    python3 research_team/patterns.py sequential     # planner -> researcher -> writer, in a line
    python3 research_team/patterns.py supervisor     # a supervisor routes each request to the right agent
    python3 research_team/patterns.py parallel       # 3 researchers at once (fan-out), then join (fan-in)
    python3 research_team/patterns.py critic         # writer <-> critic, with a round limit
    python3 research_team/patterns.py all

All agents are the course stand-in; see research_team/agents.py for the meter.
"""
import ast
import operator
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from research_team.agents import Meter, planner, researcher, writer, critic, single_agent, sources_in, wait  # noqa: E402

Q = "Should a Kochi family go for rooftop solar and an electric scooter?"


def one_vs_team():
    print("ONE AGENT vs A TEAM, same question:\n  " + Q)
    m1 = Meter()
    a1 = single_agent(Q, m1)
    m2 = Meter()
    subs = planner(Q, m2)
    findings = [(s, researcher(s, m2)) for s in subs]
    brief = writer(Q, findings, m2)
    critic(brief, m2)
    print(f"  one agent : {m1.line():<46} sources cited: {sources_in(a1)}  covers: solar only")
    print(f"  team (4)  : {m2.line():<46} sources cited: {sources_in(brief)}  covers: solar + scooter, costs + risks")
    print(f"  The team costs {m2.rs / m1.rs:.1f}x more here. Worth it for a 2-part question that needs risks too;")
    print("  not worth it for 'how much does a scooter cost?' - one agent answers that.")


def sequential():
    print("SEQUENTIAL HAND-OFFS: planner -> researcher -> writer (each agent hands its output to the next)")
    m = Meter()
    subs = planner(Q, m)
    print(f"  planner    -> {len(subs)} sub-questions")
    findings = []
    for s in subs:
        findings.append((s, researcher(s, m)))
        print(f"  researcher -> {s[:58]:<58} {sources_in(findings[-1][1])} source(s)")
    brief = writer(Q, findings, m)
    print(f"  writer     -> brief with {sources_in(brief)} numbered sources")
    print(f"  cost: {m.line()}")


# ---- supervisor ----
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
       ast.Pow: operator.pow, ast.USub: operator.neg}


def calc(expr):
    """A safe calculator tool: + - * / ** and brackets only (never eval() text from a model)."""
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
            return OPS[type(n.op)](ev(n.operand))
        raise ValueError("only numbers and + - * / ** ( ) are allowed")
    return ev(ast.parse(expr.replace(",", ""), mode="eval").body)


def route(request):
    """The supervisor's decision (a model would make it; the course stand-in uses rules you can test)."""
    r = request.lower()
    if any(w in r for w in ("hi", "hello", "thanks", "thank you")) and len(r.split()) <= 4:
        return "small_talk"
    if any(c.isdigit() for c in r) and any(w in r for w in ("emi", "total", "per month", "how much is", "%", "times")):
        return "maths"
    if len(r.split()) >= 4:
        return "research"
    return "ask"


def maths_agent(request, meter):
    import re
    if "emi" in request.lower():
        p, rate, months = [float(x.replace(",", "")) for x in re.findall(r"[\d,]+(?:\.\d+)?", request)[:3]]
        i = rate / 12 / 100
        expr = f"{p} * {i} * (1 + {i}) ** {months} / ((1 + {i}) ** {months} - 1)"
        out = f"EMI = Rs {calc(expr):,.0f} a month (safe calculator)"
    else:
        expr = re.sub(r"[^\d+\-*/(). ]", " ", request.lower().replace("times", "*")).strip()
        out = f"{expr} = {calc(expr):,.2f}"
    meter.call("You are the maths agent. Use the calculator tool. " + request, out)
    return out


def supervisor(requests=None):
    print("SUPERVISOR: one agent decides who handles each request")
    requests = requests or ["Hi there!", "Is rooftop solar worth it for a 3-bedroom home in Kochi?",
                            "EMI on 1,20,000 at 10.5% for 24 months?", "Thanks!", "scooter?"]
    m = Meter()
    for req in requests:
        who = route(req)
        m.call("You are the supervisor. Pick: research | maths | small_talk | ask. " + req, who)
        if who == "research":
            ans = researcher(req, m)
            out = f"cited answer from {sources_in(ans)} pages read"
        elif who == "maths":
            out = maths_agent(req, m)
        elif who == "small_talk":
            out = "You're welcome!" if "thank" in req.lower() else "Hello! Ask me about solar, scooters or loans."
        else:
            out = "Can you say a bit more? e.g. 'Is an e-scooter cheaper than petrol?'"
        print(f"  {req[:40]:<40} -> {who:<10} {out}")
    print(f"  cost: {m.line()} (the supervisor itself is 1 call per request)")


def parallel():
    print("PARALLEL FAN-OUT: researchers work at the same time, then the writer joins their findings")
    old = os.environ.get("SIM_LATENCY")
    os.environ["SIM_LATENCY"] = old or "0.25"
    print(f"  (simulated model delay: {os.environ['SIM_LATENCY']} s per model call; real models are slower)")
    subs = planner(Q, Meter())[:3]
    m1, t = Meter(), time.perf_counter()
    seq = [(s, researcher(s, m1)) for s in subs]
    t_seq = time.perf_counter() - t
    m2, t = Meter(), time.perf_counter()
    with ThreadPoolExecutor(max_workers=3) as ex:
        par = list(zip(subs, ex.map(lambda s: researcher(s, m2), subs)))
    t_par = time.perf_counter() - t
    same = [a for _, a in seq] == [a for _, a in par]
    print(f"  one after another: {t_seq:4.1f} s waiting   {m1.line()}")
    print(f"  all 3 at once    : {t_par:4.1f} s waiting   {m2.line()}")
    print(f"  same findings: {same}. Parallel saves waiting time, NOT money: the model calls are the same.")
    if old is None:
        del os.environ["SIM_LATENCY"]


def critic_loop(faulty=False, limit=2):
    label = "a writer that keeps adding an unsupported number" if faulty else "a normal writer"
    print(f"CRITIC LOOP with a round limit of {limit} ({label})")
    m = Meter()
    subs = planner(Q, m)
    findings = [(s, researcher(s, m)) for s in subs]
    for r in range(1, limit + 1):
        brief = writer(Q, findings, m, faulty=faulty)
        problems = critic(brief, m)
        print(f"  round {r}: critic -> {'approved' if not problems else '; '.join(problems)}")
        if not problems:
            print(f"  done after {r} round(s). cost: {m.line()}")
            return brief
    print(f"  stopped at the limit: not approved after {limit} rounds -> sent to a person with the problems listed.")
    print(f"  cost: {m.line()}  (without a limit, these two agents would argue forever and keep costing)")
    return None


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    runs = {"one-vs-team": one_vs_team, "sequential": sequential, "supervisor": supervisor,
            "parallel": parallel, "critic": lambda: (critic_loop(), print(), critic_loop(faulty=True))}
    for name, fn in runs.items():
        if what in (name, "all"):
            fn()
            print()
