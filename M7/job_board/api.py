"""The COURSE job board (M7.03 onward): the only place the job-hunt agents may search and apply.

    uvicorn job_board.api:app --port 8100           # from the M7 folder
    python3 job_board/api.py demo                   # the same calls without a server (TestClient)

  GET  /jobs?q=python&city=Kochi&mode=hybrid      search openings
  GET  /jobs/{id}                                  one opening
  POST /applications                               apply: needs an approval_id (a person said yes, M7.08)
  GET  /applications?resume_id=R01                 what was applied, for the audit log and the tracker
  GET  /board, /board/{id}                         the same board as a web page (M7.13: Playwright drives it)

Rules the board enforces (from the founder's hidden facts): at most 5 applications per resume per day;
no approval_id -> 403. All data is course-made (tools/make_job_data.py).
"""
import json
import sys
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

DATA = Path(__file__).resolve().parent.parent / "data"
DAILY_LIMIT = 5
app = FastAPI(title="Course job board (all data invented)")
APPLIED = []


def jobs():
    return json.loads((DATA / "jobs.json").read_text())["jobs"]


@app.get("/jobs")
def list_jobs(q: str = "", city: str = "", mode: str = ""):
    out = []
    for j in jobs():
        hay = " ".join([j["title"], j["description"], " ".join(j["skills"])]).lower()
        if q and not all(w in hay for w in q.lower().split()):
            continue
        if city and j["city"].lower() != city.lower():
            continue
        if mode and j["mode"] != mode:
            continue
        out.append({k: j[k] for k in ("id", "title", "company", "city", "mode", "experience", "seniority")})
    return out


@app.get("/jobs/{job_id}")
def get_job(job_id: str):
    for j in jobs():
        if j["id"] == job_id:
            return j
    raise HTTPException(404, f"no job {job_id}")


class Application(BaseModel):
    job_id: str
    resume_id: str
    cover_letter: str
    approval_id: str = ""


@app.post("/applications", status_code=201)
def apply(a: Application):
    if not a.approval_id:
        raise HTTPException(403, "no approval_id: a person must approve every application")
    get_job(a.job_id)
    today = [x for x in APPLIED if x["resume_id"] == a.resume_id and x["date"] == str(date.today())]
    if len(today) >= DAILY_LIMIT:
        raise HTTPException(429, f"daily limit of {DAILY_LIMIT} applications reached for {a.resume_id}")
    rec = {**a.model_dump(), "date": str(date.today()), "status": "applied"}
    APPLIED.append(rec)
    return {"application": len(APPLIED), "status": "applied"}


@app.get("/applications")
def applications(resume_id: str = ""):
    return [x for x in APPLIED if not resume_id or x["resume_id"] == resume_id]


PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:24px auto;padding:0 16px;color:#1d2433}}
a{{color:#0f766e}} li{{margin:6px 0}} label{{display:block;margin-top:10px;font-weight:600}}
input,textarea{{width:100%;padding:8px;font-size:15px}} button{{margin-top:12px;padding:10px 16px;background:#0f766e;color:#fff;border:0;border-radius:6px}}
#result{{margin-top:14px;font-weight:600}} small{{color:#64748b}}</style></head><body>
<p><small>COURSE job board: every company and job here is invented (M7).</small></p>{body}</body></html>"""


@app.get("/board", response_class=HTMLResponse)
def board_page():
    items = "".join(f'<li><a href="/board/{j["id"]}">{j["title"]}</a> · {j["company"]} · {j["city"]} ({j["mode"]})</li>' for j in jobs())
    return PAGE.format(title="Course job board", body=f"<h1>Openings</h1><ul>{items}</ul>")


@app.get("/board/{job_id}", response_class=HTMLResponse)
def job_page(job_id: str):
    j = get_job(job_id)
    form = (f'<h1 id="title">{j["title"]}</h1><p>{j["company"]} · {j["city"]} ({j["mode"]})</p>'
            '<h2>Apply</h2><label for="resume_id">Resume id</label><input id="resume_id">'
            '<label for="approval_id">Approval id (a person said yes)</label><input id="approval_id">'
            '<label for="letter">Cover letter</label><textarea id="letter" rows="6"></textarea>'
            '<button id="submit">Submit application</button><div id="result"></div>'
            '<script>document.getElementById("submit").onclick=async()=>{'
            'const v=id=>document.getElementById(id).value;'
            f'const r=await fetch("/applications",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{job_id:"{j["id"]}",resume_id:v("resume_id"),cover_letter:v("letter"),approval_id:v("approval_id")}})}});'
            'const d=await r.json();document.getElementById("result").textContent=r.ok?("Applied: application "+d.application):("Refused ("+r.status+"): "+d.detail);};</script>')
    return PAGE.format(title=j["title"], body=form)


if __name__ == "__main__" and sys.argv[1:] == ["demo"]:
    from fastapi.testclient import TestClient
    c = TestClient(app)
    r = c.get("/jobs", params={"q": "python", "city": "Kochi"})
    print("GET /jobs?q=python&city=Kochi ->", [f"{j['id']} {j['title']}" for j in r.json()])
    print("GET /jobs/J005 ->", c.get("/jobs/J005").json()["title"])
    r = c.post("/applications", json={"job_id": "J005", "resume_id": "R04", "cover_letter": "..."})
    print("POST /applications without approval ->", r.status_code, r.json()["detail"])
    codes = [c.post("/applications", json={"job_id": "J005", "resume_id": "R04", "cover_letter": "...", "approval_id": f"A{i}"}).status_code for i in range(6)]
    print("6 approved applications for R04 in one day ->", codes)
