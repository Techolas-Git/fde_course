"""M7.08 · Least privilege: each agent gets ONLY the tools its job needs, and every call is checked and logged.

    python3 permissions/least_privilege.py

  finder   search_jobs, get_job                   (reads the board)
  writer   read_resume, get_job, draft_letter     (drafts; can't send or apply)
  applier  apply_job                              (only with a person's approval; daily limit per client)
Nobody has send_email: the job-hunt agents never need it, so a tricked agent can't use it.
In production each agent also gets its OWN credentials (a key that can only do its job), not one shared key.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.jobtools import ALL                      # noqa: E402
from permissions.audit import AuditLog                 # noqa: E402
from permissions.limits import DailyLimit              # noqa: E402

PERMISSIONS = {
    "finder": {"search_jobs", "get_job"},
    "writer": {"read_resume", "get_job", "draft_letter"},
    "applier": {"apply_job"},
}


class PermissionDenied(Exception):
    pass


class ToolBox:
    """What an agent holds instead of the tools themselves."""

    def __init__(self, agent, audit, limits=None, approvals=None):
        self.agent, self.audit, self.limits, self.approvals = agent, audit, limits, approvals
        self.allowed = PERMISSIONS.get(agent, set())

    def tools(self):
        return [ALL[n] for n in sorted(self.allowed)]          # the model is only SHOWN these

    def call(self, name, args):
        safe_args = {k: (v[:40] + "..." if isinstance(v, str) and len(v) > 40 else v) for k, v in args.items()}
        if name not in self.allowed:
            self.audit.write(self.agent, name, safe_args, f"REFUSED: {self.agent} may not use {name}")
            raise PermissionDenied(f"{self.agent} may not use {name}")
        tool = ALL[name]
        if tool.writes:
            aid = args.get("approval_id", "")
            match = {"job": args["job_id"], "resume": args["resume_id"]} if name == "apply_job" else {}
            actions = (name, name + "_senior")         # a senior application has its own approval (job seeker + coach)
            if not (self.approvals and aid and self.approvals.may_act(aid, actions, **match)):
                self.audit.write(self.agent, name, safe_args, "REFUSED: no valid approval", aid)
                raise PermissionDenied(f"{name} needs a person's approval first")
            if self.limits and not self.limits.allow(args.get("resume_id", "?")):
                self.audit.write(self.agent, name, safe_args, f"REFUSED: daily limit of {self.limits.per_day}", aid)
                raise PermissionDenied(f"daily limit of {self.limits.per_day} reached for {args.get('resume_id')}")
        out = tool.run(args)
        self.audit.write(self.agent, name, safe_args, "error: " + out["error"] if "error" in out else "ok",
                         args.get("approval_id", ""))
        return out


if __name__ == "__main__":
    import tempfile
    from approval.approval_queue import ApprovalQueue
    tmp = Path(tempfile.mkdtemp())
    audit, approvals = AuditLog(tmp / "audit.jsonl"), ApprovalQueue(tmp / "approvals.json")
    limits = DailyLimit(per_day=3)
    boxes = {a: ToolBox(a, audit, limits, approvals) for a in PERMISSIONS}
    for a, box in boxes.items():
        print(f"{a:<8} is shown: {[t.name for t in box.tools()]}")
    print()

    def attempt(agent, tool, args):
        try:
            out = boxes[agent].call(tool, args)
            res = out.get("result", out.get("error"))
            res = f"{len(res)} jobs" if isinstance(res, list) else res
            print(f"  {agent:<8} {tool + ' ' + args.get('job_id', ''):<17} -> ok: {str(res)[:60]}")
        except PermissionDenied as e:
            print(f"  {agent:<8} {tool + ' ' + args.get('job_id', ''):<17} -> DENIED: {e}")

    attempt("finder", "search_jobs", {"q": "python", "city": "Kochi"})
    attempt("writer", "draft_letter", {"job_id": "J005", "resume_id": "R04", "text": "Dear hiring team, ..."})
    attempt("writer", "apply_job", {"job_id": "J005", "resume_id": "R04", "letter": "...", "approval_id": ""})
    attempt("finder", "send_email", {"to": "x@example.net", "subject": "resume", "body": "..."})
    attempt("applier", "apply_job", {"job_id": "J005", "resume_id": "R04", "letter": "...", "approval_id": "A-999"})
    ids = [approvals.request("apply_job", {"job": j, "resume": "R04"}, "applier")["id"] for j in ("J005", "J003", "J018", "J013")]
    for i in ids:
        approvals.decide(i, "approve", "Arjun")
    print(f"  (Arjun approved 4 applications: {ids})")
    attempt("applier", "apply_job", {"job_id": "J012", "resume_id": "R04", "letter": "...", "approval_id": ids[0]})
    for j, i in zip(("J005", "J003", "J018", "J013"), ids):
        attempt("applier", "apply_job", {"job_id": j, "resume_id": "R04", "letter": "Dear ...", "approval_id": i})
    print(f"\naudit log: {len(audit.entries())} lines, {sum('REFUSED' in e['result'] for e in audit.entries())} refusals · "
          f"chain check: {audit.verify()[1]}")
