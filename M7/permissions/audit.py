"""M7.08 · An audit log you can trust: append-only, and each line carries the hash of the line before it.

    python3 permissions/audit.py          # write 4 entries, check the chain, then tamper with one and check again

If anyone edits or deletes an old line, verify() finds the break. Every tool call an agent makes (allowed or
refused) is written here: who, which tool, which arguments (no personal data), the result, the approval id.
"""
import hashlib
import json
import time
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent / "data" / "audit.jsonl"


class AuditLog:
    def __init__(self, path=DEFAULT, clock=time.time):
        self.path, self.clock = Path(path), clock
        self.path.touch()

    def _last_hash(self):
        lines = self.path.read_text().strip().splitlines()
        return json.loads(lines[-1])["hash"] if lines else "start"

    def write(self, who, tool, args, result, approval_id=""):
        entry = {"at": round(self.clock(), 3), "who": who, "tool": tool, "args": args, "result": result,
                 "approval_id": approval_id, "prev": self._last_hash()}
        entry["hash"] = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()[:16]
        with self.path.open("a") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def entries(self):
        return [json.loads(x) for x in self.path.read_text().strip().splitlines() if x]

    def verify(self):
        prev = "start"
        for i, e in enumerate(self.entries(), 1):
            body = {k: v for k, v in e.items() if k != "hash"}
            if e["prev"] != prev or hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16] != e["hash"]:
                return False, f"line {i} was changed or a line before it was removed"
            prev = e["hash"]
        return True, f"all {i if self.entries() else 0} lines intact"


if __name__ == "__main__":
    import tempfile
    log = AuditLog(Path(tempfile.mkdtemp()) / "audit.jsonl", clock=iter(range(1000, 2000)).__next__)
    log.write("finder", "search_jobs", {"q": "python", "city": "Kochi"}, "5 jobs")
    log.write("writer", "apply_job", {"job_id": "J005"}, "REFUSED: writer may not use apply_job")
    log.write("applier", "apply_job", {"job_id": "J005", "resume_id": "R04"}, "applied", approval_id="A-001")
    log.write("applier", "apply_job", {"job_id": "J013", "resume_id": "R04"}, "REFUSED: no approval")
    for e in log.entries():
        print(f"  {e['hash']}  prev={e['prev']:<16} {e['who']:<8} {e['tool']:<12} {e['result']}")
    print("verify ->", log.verify())
    lines = log.path.read_text().splitlines()
    lines[1] = lines[1].replace("REFUSED: writer may not use apply_job", "ok")        # someone hides a refusal
    log.path.write_text("\n".join(lines) + "\n")
    print("after someone edits line 2 ->", log.verify())
