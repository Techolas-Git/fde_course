"""M7.08 · An approval queue: risky actions wait for a person; NO ANSWER MEANS NO ACTION; every decision is logged.

    python3 approval/approval_queue.py           # the demo: policy, approve, reject, edit, timeout, the log

Approve only what is risky (from the risk and approval register), or people start clicking "yes" without
reading (approval fatigue). Store: a JSON file (data/approvals.json) so a request survives a restart; with
LangGraph, the paused run itself waits in the checkpointer and this queue holds what the person sees.
"""
import json
import sys
import time
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# From the risk and approval register (M7.04): what needs a person, and how long we wait for one.
POLICY = {
    "search_jobs": None, "get_job": None, "read_resume": None, "draft_letter": None,    # no outside effect
    "apply_job": {"approver": "job seeker", "timeout_h": 48},     # hidden fact: no answer in 48 h = do not apply
    "apply_job_senior": {"approver": "job seeker + coach", "timeout_h": 48},
    "send_follow_up": {"approver": "job seeker", "timeout_h": 48},
    "publish_brief": {"approver": "editor", "timeout_h": 24},
    "delete_my_data": {"approver": "job seeker (confirm)", "timeout_h": 24},
}


def needs_approval(action):
    if action not in POLICY:
        return {"approver": "admin", "timeout_h": 24}           # unknown action: treat as risky, never auto-run
    return POLICY[action]


class ApprovalQueue:
    def __init__(self, path=None, clock=time.time):
        self.path, self.clock = Path(path or DATA / "approvals.json"), clock
        if not self.path.exists():
            self.path.write_text("[]")

    def _all(self):
        return json.loads(self.path.read_text())

    def _save(self, rows):
        self.path.write_text(json.dumps(rows, indent=1, ensure_ascii=False))

    def request(self, action, payload, requested_by):
        rule = needs_approval(action)
        if rule is None:
            return {"id": None, "status": "auto", "why": f"{action} has no outside effect"}
        rows = self._all()
        for r in rows:        # safe to repeat: the same pending request is returned, not a second one
            if r["status"] == "pending" and r["action"] == action and all(
                    r["payload"].get(k) == payload.get(k) for k in ("job", "resume", "text")):
                return r
        row = {"id": f"A-{len(rows) + 1:03d}", "action": action, "payload": payload, "requested_by": requested_by,
               "approver": rule["approver"], "created": self.clock(), "deadline": self.clock() + rule["timeout_h"] * 3600,
               "status": "pending", "log": [["requested", requested_by, self.clock()]]}
        self._save(rows + [row])
        return row

    def decide(self, approval_id, choice, by, text=None, reason=""):
        rows = self._all()
        row = next(r for r in rows if r["id"] == approval_id)
        self._expire(row)
        if row["status"] != "pending":
            raise ValueError(f"{approval_id} is already {row['status']}: a late answer changes nothing")
        if choice not in ("approve", "edit", "reject"):
            raise ValueError("choice must be approve, edit or reject")
        row["status"] = {"approve": "approved", "edit": "approved (edited)", "reject": "rejected"}[choice]
        if text:
            row["payload"] = {**row["payload"], "edited_text": text}
        row["log"].append([row["status"], by, self.clock(), reason])
        self._save(rows)
        return row

    def _expire(self, row):
        if row["status"] == "pending" and self.clock() > row["deadline"]:
            row["status"] = "expired - no action"
            row["log"].append(["expired: nobody answered in time, so nothing was done", "system", self.clock()])

    def status(self, approval_id):
        rows = self._all()
        row = next((r for r in rows if r["id"] == approval_id), None)
        if row is None:
            return "unknown - no such approval"
        self._expire(row)
        self._save(rows)
        return row["status"]

    def may_act(self, approval_id, action=None, **must_match):
        """The ONLY question the code that acts should ask. An approval is for ONE action on ONE thing:
        may_act("A-001", "apply_job", job="J005", resume="R04") is False if A-001 approved a different job."""
        if not self.status(approval_id).startswith("approved"):
            return False
        row = next(r for r in self._all() if r["id"] == approval_id)
        if action and row["action"] not in (action if isinstance(action, tuple) else (action,)):
            return False
        return all(row["payload"].get(k) == v for k, v in must_match.items())

    def pending(self):
        rows = self._all()
        for r in rows:
            self._expire(r)
        self._save(rows)
        return [r for r in rows if r["status"] == "pending"]


class FakeClock:
    def __init__(self, t=1_765_000_000.0):
        self.t = t

    def __call__(self):
        return self.t

    def advance(self, hours):
        self.t += hours * 3600


if __name__ == "__main__":
    import tempfile
    clock = FakeClock()
    q = ApprovalQueue(Path(tempfile.mkdtemp()) / "approvals.json", clock)
    print("POLICY (from the register): which actions wait for a person")
    for a in ("search_jobs", "draft_letter", "apply_job", "apply_job_senior", "send_whatsapp"):
        r = needs_approval(a)
        print(f"  {a:<17} -> {'runs by itself' if r is None else 'waits for ' + r['approver'] + ', ' + str(r['timeout_h']) + ' h'}"
              + ("   (not in the register: treated as risky)" if a not in POLICY else ""))
    print()
    auto = q.request("draft_letter", {"job": "J005"}, "writer-agent")
    a1 = q.request("apply_job", {"job": "J005", "resume": "R04"}, "applier-agent")
    a2 = q.request("apply_job", {"job": "J017", "resume": "R04"}, "applier-agent")
    a3 = q.request("send_follow_up", {"job": "J003", "resume": "R01", "text": "Dear hiring team, ..."}, "tracker-agent")
    a4 = q.request("apply_job", {"job": "J013", "resume": "R06"}, "applier-agent")
    print(f"draft_letter      -> {auto['status']} ({auto['why']})")
    print(f"4 risky requests  -> pending: {[r['id'] for r in q.pending()]}")
    q.decide(a1["id"], "approve", "Arjun (job seeker)")
    q.decide(a2["id"], "reject", "Arjun (job seeker)", reason="internship, not what I want")
    q.decide(a3["id"], "edit", "Anu (job seeker)", text="Dear Ms Nair, I'm following up on ...")
    clock.advance(49)
    print(f"after 49 hours    -> {a4['id']}: {q.status(a4['id'])}")
    for a in (a1, a2, a3, a4):
        print(f"  may_act({a['id']}, {a['action']}, {a['payload']['job']}) -> {q.may_act(a['id'])}")
    try:
        q.decide(a4["id"], "approve", "Vishnu (job seeker)")
    except ValueError as e:
        print(f"late 'yes' for {a4['id']} -> refused: {e}")
    print("\nTHE APPROVAL LOG (who decided what, and when)")
    for r in q._all():
        for entry in r["log"]:
            print(f"  {r['id']} {r['action']:<15} {entry[0]:<55} by {entry[1]}")
