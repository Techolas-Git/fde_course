"""STARTER · The job-hunt agents as one graph (M7.14 sprint 1). find and write are wired for you.

    python3 jobhunt/supervisor.py R04          # find -> write -> WAIT for the job seeker -> apply what they approved

    find      the finder scores the board against the resume (reasons, concerns, who must approve)
    write     the writer drafts one letter per match; fact_check() must pass, or the match is dropped
    approve   creates one approval request per letter, then interrupt(): the run stops until a person answers
    apply     applies ONLY what was approved for that exact job, through the applier's ToolBox
              (least privilege, daily limit of 3, audit log); the job board refuses anything without an approval_id
"""
import sys
import tempfile
from pathlib import Path
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.lg import StateGraph, START, END, MemorySaver, Command, interrupt   # noqa: E402
from approval.approval_queue import ApprovalQueue                                  # noqa: E402
from jobhunt.finder import find_matches                                            # noqa: E402
from jobhunt.writer import write                                                   # noqa: E402
from permissions.audit import AuditLog                                             # noqa: E402
from permissions.least_privilege import ToolBox, PermissionDenied                  # noqa: E402
from permissions.limits import DailyLimit                                          # noqa: E402


class HuntState(TypedDict, total=False):
    resume_id: str
    matches: list
    letters: list
    requests: list
    answers: dict
    results: list


def build(queue, audit, limits=None, checkpointer=None, top=4):
    applier = ToolBox("applier", audit, limits or DailyLimit(3), queue)

    def find(s):
        top_matches, _ = find_matches(s["resume_id"], top=top)
        return {"matches": [m.model_dump() for m in top_matches]}

    def write_letters(s):
        out = []
        for m in s["matches"]:
            letter, problems = write(s["resume_id"], m["job_id"])
            audit.write("writer", "draft_letter", {"job_id": m["job_id"]}, "ok" if not problems else f"dropped: {problems}")
            if not problems:
                out.append({**m, "letter": letter})
        return {"letters": out}

    def approve(s):
        """TODO 7: one approval request per letter, then wait for the person.
        - action "apply_job_senior" when l["needs"] == "job seeker + coach", else "apply_job"
        - queue.request(action, {"job": ..., "resume": ..., "why": ..., "letter": ...}, "applier-agent")
        - answers = interrupt({"waiting_for": "job seeker", "requests": reqs})
        Careful: on resume this node RUNS AGAIN FROM THE TOP. queue.request() returns the same pending
        request when called twice, so it's safe; don't add anything before interrupt() that isn't."""
        raise NotImplementedError

    def apply(s):
        """TODO 8: for each request, record the person's answer with queue.decide(...), then apply ONLY the approved
        ones with applier.call("apply_job", {... "approval_id": r["id"]}). Senior roles need the coach's yes too.
        Catch PermissionDenied (daily limit, no approval) and report it; never retry around it."""
        raise NotImplementedError

    g = StateGraph(HuntState)
    for n, f in [("find", find), ("write", write_letters), ("approve", approve), ("apply", apply)]:
        g.add_node(n, f)
    g.add_edge(START, "find")
    g.add_edge("find", "write")
    g.add_edge("write", "approve")
    g.add_edge("approve", "apply")
    g.add_edge("apply", END)
    return g.compile(checkpointer=checkpointer or MemorySaver())


if __name__ == "__main__":
    rid = sys.argv[1] if len(sys.argv) > 1 else "R04"
    tmp = Path(tempfile.mkdtemp())
    queue, audit = ApprovalQueue(tmp / "approvals.json"), AuditLog(tmp / "audit.jsonl")
    from job_board import api as board
    app = build(queue, audit)
    cfg = {"configurable": {"thread_id": f"hunt-{rid}"}}
    st = app.invoke({"resume_id": rid}, cfg)
    print(f"Matches for {rid}: " + ", ".join(f"{m['job_id']} ({m['score']})" for m in st["matches"]))
    print(f"Letters that passed the fact check: {len(st['letters'])}")
    reqs = st["__interrupt__"][0].value["requests"]
    print(f"PAUSED, waiting for the job seeker. Applications so far on the board: {len(board.APPLIED)}")
    for r in reqs:
        print(f"  {r['id']} {r['job']} {r['title']} ({r['action']})")
    answers = {r["id"]: ("reject" if r["job"] == "J017" else "approve") for r in reqs}
    if any(r["action"] == "apply_job_senior" for r in reqs):
        answers = {r["id"]: {"job seeker": "approve", "coach": "approve"} for r in reqs}
    print("Job seeker answers:", answers)
    final = app.invoke(Command(resume=answers), cfg)
    for job, res in final["results"]:
        print(f"  {job}: {res}")
    print(f"Board now has {len(board.APPLIED)} application(s) · audit: {len(audit.entries())} lines, {audit.verify()[1]}")
