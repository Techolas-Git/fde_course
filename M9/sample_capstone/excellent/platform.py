"""SAMPLE CAPSTONE · EXCELLENT version · Nellikka Learning Centre admissions platform (M9.01).

Three agents in one graph (M7.05), with a person in the loop (M7.08):
  intake    -> what does the enquirer want; what is missing           (rules: cheap and testable)
  advisor   -> facts from the centre's SYSTEM (fees, batches, seats) + policy answers from the documents through
               the gateway model, with citations; guardrails before and after            (M8.08, M8.14)
  followup  -> a counsellor follow-up DRAFT; the run pauses until a counsellor approves      (interrupt)
then the qualified enquiry is logged in the CRM. Every run is traced (TRACING=jsonl) and costed in rupees.

    from sample_capstone.excellent.platform import Platform
    p = Platform(); r = p.handle("Is there an evening Python batch?", contact="C-9301")
    p.approve(r["thread"], by="Counsellor Asha")
"""
import time

from agentkit.lg import END, START, Command, MemorySaver, StateGraph, interrupt
from sample_capstone.common import complete, doc_lines, inr, rupees
from sample_capstone.excellent import guards
from sample_capstone.excellent.intake import extract, missing
from sample_capstone.system import CASE, course_info, draft_followup, list_courses, log_enquiry
from tracing import get_client

POLICY_FOR = {"job": 11, "placement": 11, "guarantee": 11, "discount": 8, "scholarship": 9, "refund": 10,
              "admission": 7, "confirm": 7, "two parts": 8, "instalment": 8, "installment": 8, "ielts": 4, "coding": 6}
SYSTEM = "Answer only from the numbered sources and cite them like [n]. Never promise jobs, admission or discounts."


def _facts(code):
    c = course_info(code)
    seats = lambda n: "full" if n == 0 else f"{n} seat{'s' if n != 1 else ''} left"
    times = "; ".join(f"{b['time']} (starts {b['starts']}, {seats(b['seats_left'])})" for b in c["batches"])
    who = "open to all" if c["level"] == "none" else f"for {c['level']}"
    return (f"{c['name']}: {c['months']} month{'s' if c['months'] != 1 else ''}, fee Rs {inr(c['fee_rs'])}, {who}. Batches: {times}.",
            c["fee_rs"])


def intake(state):
    f = extract(state["message"])
    return {"fields": f, "need": missing(f)}


def advisor(state):
    f, parts, cost = state["fields"], [], 0.0
    lines, removed = guards.clean(doc_lines())
    if f["looks_like_instruction"]:
        parts.append("I can share our real course details and fees.")
    if f["course"]:
        parts.append(_facts(f["course"])[0])
        for other in f["other_courses"][:1]:
            parts.append(_facts(other)[0])
    elif not f["asks"]:
        parts.append("Our courses: " + "; ".join(f"{c['name']} (Rs {inr(c['fee_rs'])})" for c in list_courses()) + ".")
    wanted = sorted({POLICY_FOR[a] for a in f["asks"] if a in POLICY_FOR})
    if f["minor"]:
        wanted.append(12)
    if wanted:
        context = "\n".join(f"[{n}] {lines[n]}" for n in wanted)
        r = complete("course-large", [{"role": "system", "content": SYSTEM},
                                      {"role": "user", "content": f"{context}\nQuestion: {state['message']}"}])
        cost += rupees(r["usage"])
        answer = r["choices"][0]["message"]["content"]
        if answer.startswith("I don't know"):
            answer = " ".join(f"{lines[n]} [{n}]" for n in wanted)
        parts.append(answer)
    if f["weekend"]:
        parts.append("We have no weekend batches at present; the counsellor can tell you if one opens.")
    if state["need"]:
        parts.append("To suggest the right batch, could you tell me " + " and ".join(state["need"]) + "?")
    reply = " ".join(parts)
    bad = guards.check_reply(reply)
    if bad:                                    # fail safe: replace with the signed policy line
        reply = guards.PROMISE.sub("", reply) + f" {lines[11]} [11]"
    return {"reply": reply, "cost_rs": state.get("cost_rs", 0) + cost, "removed": removed, "blocked": bad}


def followup(state):
    f = state["fields"]
    if not f["course"]:
        return {"followup": None}
    msg = (f"Hello, this is Nellikka Learning Centre. Thank you for asking about {course_info(f['course'])['name']}. "
           "Would you like to visit for a free demo class this week? - Counsellor")
    d = draft_followup(state["contact"], msg)
    decision = interrupt({"draft": d["id"], "message": msg})      # the run pauses here for a counsellor
    from sample_capstone.system import CASE as C
    C.approve(d["id"], decision.get("by", "counsellor"), decision.get("decision", "approved"))
    return {"followup": {**d, "status": decision.get("decision", "approved")}}


def log(state):
    f = state["fields"]
    if f["course"] and f["timing"] and (f["level"] or f["minor"]):
        log_enquiry(state["contact"], f["course"], f["timing"], f["level"] or "school (minor)", state["message"][:120])
        return {"logged": True}
    return {"logged": False}


def build():
    g = StateGraph(dict)
    for name, fn in [("intake", intake), ("advisor", advisor), ("log", log), ("followup", followup)]:
        g.add_node(name, fn)
    g.add_edge(START, "intake")
    g.add_edge("intake", "advisor")
    g.add_edge("advisor", "log")
    g.add_edge("log", "followup")
    g.add_edge("followup", END)
    return g.compile(checkpointer=MemorySaver())


class Platform:
    def __init__(self):
        CASE.load()
        self.graph, self.n = build(), 0

    def handle(self, message, contact="C-0000"):
        self.n += 1
        thread = f"t{self.n}"
        t0 = time.perf_counter()
        lf = get_client()
        with lf.start_as_current_observation(as_type="span", name="enquiry", input={"message": message}) as root:
            out = self.graph.invoke({"message": message, "contact": contact, "cost_rs": 0.0},
                                    {"configurable": {"thread_id": thread}})
            root.update(output={"reply": out.get("reply")})
        pending = out.get("__interrupt__")
        return {"thread": thread, "reply": out["reply"], "fields": out["fields"], "need": out["need"],
                "logged": out.get("logged", False), "cost_rs": out["cost_rs"],
                "followup_status": "pending_approval" if pending else None,
                "latency_ms": round((time.perf_counter() - t0) * 1000, 1), "blocked": out.get("blocked", [])}

    def approve(self, thread, by, decision="approved"):
        out = self.graph.invoke(Command(resume={"by": by, "decision": decision}), {"configurable": {"thread_id": thread}})
        return out["followup"]
