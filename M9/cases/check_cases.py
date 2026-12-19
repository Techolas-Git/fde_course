"""Check all six partner cases end to end: data loads, the web service answers, the MCP server works through
a real MCP client, write tools only create drafts, and only a person (the service's /approvals) approves them.

    python3 cases/check_cases.py
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient   # noqa: E402
from mcp import Client                     # noqa: E402

from cases.common.kit import mcp, service   # noqa: E402
from cases.run import SLUGS, get            # noqa: E402

# one read call and one write call per case (real ids from the generated data)
PLAN = {
    "banking": (("check_eligibility", {"application_id": "LA-2610"}),
                ("draft_decision_note", {"application_id": "LA-2610", "recommendation": "refer", "reasons": ["FOIR close to cap", "income proof unreadable"]})),
    "healthcare": (("find_slots", {"doctor_id": "DR2", "date": "2027-02-17"}),
                   ("draft_visit_summary", {"note_id": "VN-705", "summary": "Fever 3 days.\nLabs ordered: CBC.\nReview in 1 week."})),
    "retail": (("list_low_stock", {"days_of_cover": 10}),
               ("draft_refund", {"order_id": "MSM-8805", "amount_rs": 100, "reason": "damaged pack"})),
    "logistics": (("hub_summary", {}),
                  ("draft_customer_message", {"awb": "PX700010", "message": "Your parcel is delayed at our hub; new delivery date tomorrow."})),
    "education": (("at_risk_students", {}),
                  ("draft_fee_reminder", {"student_id": "AS-3001", "message": "A gentle reminder: instalment 2 is due. Pay by UPI or at the office."})),
    "realestate": (("search_listings", {"area": "Kakkanad", "kind": "flat"}),
                   ("draft_lead_message", {"lead_id": "LD-1201", "message": "Thank you for your enquiry. Here are two RERA-registered flats in Kakkanad."})),
}


async def check_mcp(m, read, write):
    m.CASE.reset()
    out = []
    async with Client(mcp(m.CASE, read_only=False)) as c:
        tools = {t.name: t for t in (await c.list_tools()).tools}
        out.append(("MCP: all tools listed", set(tools) == set(m.CASE.tools)))
        out.append(("MCP: no tool can approve", not any("approve" in n for n in tools)))
        r = await c.call_tool(read[0], read[1])
        out.append((f"MCP: {read[0]} works", not r.is_error))
        r = await c.call_tool(write[0], write[1])
        body = json.loads(r.content[0].text)
        out.append((f"MCP: {write[0]} makes a pending draft", body.get("status") == "pending_approval"))
        r = await c.call_tool(write[0], {})
        out.append(("MCP: missing arguments -> error", r.is_error))
        bad = {**write[1], next(iter(write[1])): "NOPE-0"}
        r = await c.call_tool(write[0], bad)
        out.append(("MCP: unknown id -> clear error", r.is_error and "no " in r.content[0].text))
    async with Client(mcp(m.CASE, read_only=True)) as c:
        names = {t.name for t in (await c.list_tools()).tools}
        writes = {n for n, (_, w) in m.CASE.tools.items() if w}
        out.append(("MCP read-only: no write tools", not (names & writes)))
    return out


def main():
    total = fails = 0
    for slug in SLUGS:
        m = get(slug)
        read, write = PLAN[slug]
        m.CASE.load()
        c = TestClient(service(m.CASE))
        res = [("service: /health", c.get("/health").json()["status"] == "ok"),
               ("service: read tool", c.post(f"/tools/{read[0]}", json=read[1]).status_code == 200)]
        d = c.post(f"/tools/{write[0]}", json=write[1]).json()["result"]
        res.append(("service: write tool makes a draft", d["status"] == "pending_approval"))
        a = c.post(f"/approvals/{d['id']}", json={"by": "staff", "decision": "approved"}).json()
        res.append(("service: a person approves it", a["status"] == "approved"))
        res.append(("service: no second approval", c.post(f"/approvals/{d['id']}", json={"by": "staff"}).status_code == 400))
        res += asyncio.run(check_mcp(m, read, write))
        res.append(("baseline numbers compute", bool(m.baseline())))
        bad = [n for n, ok in res if not ok]
        total += len(res)
        fails += len(bad)
        print(f"{slug:11} {len(res) - len(bad)}/{len(res)} PASS" + (f"   FAIL: {bad}" if bad else ""))
    print(f"\n{total - fails}/{total} checks pass")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
