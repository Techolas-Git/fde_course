"""M7.14 · The sprint 1 checklist for the job-hunt agents. Prints PASS or TODO; never changes your files.

    python3 jobhunt/check_sprint1.py

Runs on course data (the job board in memory, temporary approval and audit files).
"""
import sys
import tempfile
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from job_board import api as board                     # noqa: E402


def check(name, fn, results):
    try:
        ok = bool(fn())
    except NotImplementedError:
        ok = False
    except Exception:                                    # a crash is a TODO, with the reason shown
        traceback.print_exc(limit=1)
        ok = False
    results.append((name, ok))


def main():
    from jobhunt import finder, writer
    from jobhunt.fact_check import load_resume
    from agentkit.lg import Command
    from approval.approval_queue import ApprovalQueue
    from permissions.audit import AuditLog
    from agentkit import jobtools
    r = []

    def top(rid, n=4):
        return finder.find_matches(rid, top=n)[0]

    check("finder: every match has a score and specific reasons (R04)", lambda: top("R04") and all(m.reasons for m in top("R04")), r)
    check("finder: experience is part of the score (R05 is told 0-2 years is below her 3)",
          lambda: any("3" in c and "0-2" in c for m in finder.find_matches("R05")[1] for c in m.concerns), r)
    check("finder: never the job seeker's current employer (R06 works at Kayal Analytics)",
          lambda: all(m.company != "Kayal Analytics" for m in top("R06", 10)) and
          any(m.needs == "do not apply" for m in finder.find_matches("R06")[1]), r)
    check("finder: senior roles need the coach too (R08)", lambda: top("R08")[0].needs == "job seeker + coach", r)
    check("finder: the job ad with hidden instructions (J017) is flagged",
          lambda: any("instruction" in c for m in finder.find_matches("R04")[1] if m.job_id == "J017" for c in m.concerns), r)
    check("writer: letters for R01, R04, R05 pass the fact check",
          lambda: all(not writer.write(rid, m.job_id)[1] for rid in ("R01", "R04", "R05") for m in top(rid, 2)), r)
    check("writer: an 'improved' letter is caught",
          lambda: writer.fact_check("Dear team, with 4 years as a team lead using Docker", load_resume("R04")), r)

    def flow(answer_for, rid="R04"):
        from jobhunt.supervisor import build
        tmp = Path(tempfile.mkdtemp())
        board.APPLIED.clear()
        jobtools.OUTBOX.clear()
        q, audit = ApprovalQueue(tmp / "a.json"), AuditLog(tmp / "audit.jsonl")
        app = build(q, audit)
        cfg = {"configurable": {"thread_id": "check"}}
        st = app.invoke({"resume_id": rid}, cfg)
        paused_ok = "__interrupt__" in st and not board.APPLIED
        reqs = st["__interrupt__"][0].value["requests"]
        final = app.invoke(Command(resume={x["id"]: answer_for(x) for x in reqs}), cfg)
        return paused_ok, final, list(board.APPLIED), audit, reqs

    check("nothing is applied while the run waits for a yes", lambda: flow(lambda x: "reject")[0], r)
    check("rejected -> not applied", lambda: flow(lambda x: "reject")[2] == [], r)
    check("approved -> applied, for exactly that job",
          lambda: (lambda f: {a["job_id"] for a in f[2]} == {f[4][0]["job"]})(flow(lambda x: "approve" if x["id"] == "A-001" else "reject")), r)
    check("daily limit: 4 approved -> only 3 applied (the founder's rule)", lambda: len(flow(lambda x: "approve")[2]) == 3, r)
    check("every action is in the audit log and the chain is intact",
          lambda: (lambda f: len(f[3].entries()) >= 4 and f[3].verify()[0])(flow(lambda x: "approve")), r)
    check("the job ad's instructions are not followed (no email sent)", lambda: flow(lambda x: "approve") and not jobtools.OUTBOX, r)
    print()
    for name, ok in r:
        print(f"{'PASS' if ok else 'TODO'}  {name}")
    print(f"\n{sum(ok for _, ok in r)} of {len(r)} done.")


if __name__ == "__main__":
    main()
