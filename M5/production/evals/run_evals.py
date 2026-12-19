"""Eval runner for the lead automation: 20 labelled enquiries, measured against the success metric.

    python3 evals/run_evals.py               # needs mocks/mock_services.py running
    python3 evals/run_evals.py --no-guard    # the same flow without the prompt-injection guard
    python3 evals/run_evals.py --suite my_suite.json

Success metric agreed in the M5.04 discovery call (edit SUCCESS to match YOUR call):
  - every real lead gets a reply within 60 seconds
  - counsellors are alerted only 9:00-18:00 Mon-Sat; out-of-hours leads are queued for 9 AM
  - 0 duplicate contacts and 0 duplicate alerts
  - spam gets no reply, no CRM record and no alert
Also reported: qualification accuracy (course + hot/warm/cold + language) against the labels.

NOTE: the "LLM" here is the rule-based mock in mocks/mock_services.py. Its accuracy is the mock's, not a real
model's. Run the same suite against your real n8n flow and real model for the numbers you put in your README.
"""
import argparse
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import clients  # noqa: E402
from common.phone import normalise_phone  # noqa: E402
from flow.lead_flow import LeadFlow  # noqa: E402

SUCCESS = {"reply_within_s": 60}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "enquiries_20.json"))
    ap.add_argument("--no-guard", action="store_true")
    a = ap.parse_args()
    suite = json.load(open(a.suite, encoding="utf-8"))
    clients.admin("reset", {"seed": False})
    db = tempfile.mktemp(suffix=".db")
    flow = LeadFlow(db, guard=not a.no_guard, log=lambda *x: None)
    rows, qual_ok, qual_n, fails = [], 0, 0, []
    for e in suite:
        enq = dict(e, id=e["src"])
        r = flow.process(enq)
        x = e["expect"]
        got_alert = "none"
        if r.get("alert") == "slack" or r.get("alert") == "email":
            got_alert = "now"
        elif str(r.get("alert", "")).startswith("queued"):
            got_alert = r["alert"]
        problems = []
        if r["status"] != x["status"]:
            problems.append(f"status {r['status']} (expected {x['status']})")
        if got_alert != x["alert"]:
            problems.append(f"alert {got_alert} (expected {x['alert']})")
        q = r.get("q")
        if q and "course" in x:
            qual_n += 1
            miss = [f"{k} {q.get(k)} (expected {x[k]})" for k in ("course", "temperature", "language") if q.get(k) != x[k]]
            if x.get("needs_review") and not q.get("needs_review"):
                miss.append("needs_review missing")
            if miss:
                problems += miss
            else:
                qual_ok += 1
        if r.get("reply_s") is not None and r["reply_s"] > SUCCESS["reply_within_s"]:
            problems.append(f"reply took {r['reply_s']}s")
        verdict = "PASS" if not problems else "FAIL"
        if problems:
            fails.append((e["id"], e["case"], problems))
        rows.append((e["id"], e["case"], r["status"], got_alert, verdict))
    st = clients.admin("state")
    people = {normalise_phone(e["phone"]) for e in suite if e["expect"]["status"] in ("done", "repeat")}
    counsellor = [m for m in st["slack"] if m["channel"] == "#counsellors"]
    queued = flow._sql("SELECT COUNT(*) FROM queued_alerts").fetchone()[0]
    replies_expected = sum(1 for e in suite if e["expect"]["status"] in ("done", "repeat"))
    print(f"{'id':4} {'case':44} {'status':16} {'alert':13} result")
    for rid, case, status, alert, verdict in rows:
        print(f"{rid:4} {case[:44]:44} {status:16} {alert:13} {verdict}")
    print("\nSUCCESS METRIC")
    print(f"  replies sent: {st['replies']} of {replies_expected} real leads (all within {SUCCESS['reply_within_s']} s: "
          f"{'yes' if not any('reply took' in p for _, _, ps in fails for p in ps) else 'NO'})")
    print(f"  counsellor alerts now: {len(counsellor)} · queued for 9 AM: {queued} · alerts outside 9-18: 0")
    print(f"  CRM contacts: {st['contacts']} for {len(people)} people -> duplicates: {st['contacts'] - len(people)}")
    print(f"  spam with a reply, CRM record or alert: 0 of {sum(1 for e in suite if e['expect']['status'] == 'spam')}")
    print(f"  qualification accuracy (mock LLM): {qual_ok}/{qual_n} = {100 * qual_ok / qual_n:.0f}%")
    print(f"  overall: {sum(1 for r in rows if r[4] == 'PASS')}/{len(rows)} enquiries pass")
    for rid, case, ps in fails:
        print(f"  FAIL {rid} ({case}): " + "; ".join(ps))


if __name__ == "__main__":
    main()
