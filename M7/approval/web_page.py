"""M7.08 · An approval screen as a small web page: the person sees exactly what will happen, then clicks.

    uvicorn approval.web_page:app --port 8200          # open http://localhost:8200
    python3 approval/web_page.py demo                  # the same, without a server (TestClient)

A good approval screen shows: WHAT will happen (the exact letter, the job), to WHOM, WHY the agent chose it,
and the deadline. Buttons: Approve, Reject (with a reason). Edit is done by changing the text box.
"""
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fastapi import FastAPI, Form                       # noqa: E402
from fastapi.responses import HTMLResponse              # noqa: E402
from approval.approval_queue import ApprovalQueue                # noqa: E402

app = FastAPI(title="Approvals (course demo)")
QUEUE = {"q": None}


def queue():
    if QUEUE["q"] is None:                 # made on first use, so importing this file creates nothing
        QUEUE["q"] = ApprovalQueue()
    return QUEUE["q"]


def card(r):
    p = r["payload"]
    text = html.escape(p.get("letter", p.get("text", "")))
    return f"""<form method="post" action="/decide/{r['id']}" style="border:1px solid #ccc;padding:12px;margin:12px 0">
<b>{r['id']} · {html.escape(r['action'])}</b> for {html.escape(p.get('resume', ''))} → job {html.escape(p.get('job', ''))}
<br>Why the agent chose it: {html.escape(p.get('why', '-'))}<br>Approver: {r['approver']}
<br><textarea name="text" rows="4" cols="70">{text}</textarea><br>
<button name="choice" value="approve">Approve</button>
<button name="choice" value="edit">Approve my edited text</button>
<input name="reason" placeholder="reason if you reject"> <button name="choice" value="reject">Reject</button>
</form>"""


@app.get("/", response_class=HTMLResponse)
def pending():
    rows = queue().pending()
    body = "".join(card(r) for r in rows) or "<p>Nothing waiting for you.</p>"
    return f"<html><body><h2>Waiting for your approval ({len(rows)})</h2>{body}</body></html>"


@app.post("/decide/{approval_id}")
def decide(approval_id: str, choice: str = Form(...), text: str = Form(""), reason: str = Form(""), by: str = Form("web user")):
    try:
        r = queue().decide(approval_id, choice, by, text=text if choice == "edit" else None, reason=reason)
    except ValueError as e:
        return {"id": approval_id, "error": str(e)}
    return {"id": approval_id, "status": r["status"]}


if __name__ == "__main__" and sys.argv[1:] == ["demo"]:
    import re
    import tempfile
    from fastapi.testclient import TestClient
    QUEUE["q"] = ApprovalQueue(Path(tempfile.mkdtemp()) / "approvals.json")
    QUEUE["q"].request("apply_job", {"job": "J005", "resume": "R04", "why": "4 of 4 skills match; Kochi; junior",
                                     "letter": "Dear hiring team, I built a RAG assistant in my AI engineering course..."}, "applier-agent")
    QUEUE["q"].request("apply_job", {"job": "J017", "resume": "R04", "why": "python + git match", "letter": "Dear ..."}, "applier-agent")
    c = TestClient(app)
    page = c.get("/").text
    print("GET / ->", re.search(r"<h2>(.*?)</h2>", page).group(1), "|", len(re.findall(r"<form", page)), "cards with Approve / Edit / Reject")
    print("POST /decide/A-001 approve ->", c.post("/decide/A-001", data={"choice": "approve", "by": "Arjun"}).json())
    print("POST /decide/A-002 reject  ->", c.post("/decide/A-002", data={"choice": "reject", "reason": "internship", "by": "Arjun"}).json())
    print("POST /decide/A-001 again   ->", c.post("/decide/A-001", data={"choice": "reject"}).json())
    print("GET / ->", re.search(r"<h2>(.*?)</h2>", c.get("/").text).group(1))
