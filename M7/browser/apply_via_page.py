"""M7.13 (optional, self-study) · A browser agent that submits an ALREADY APPROVED application on the course job
board's web page, and keeps screenshots as evidence.

    python3 browser/apply_via_page.py                 # demo: approve J005 for R04, then the browser applies it
    python3 browser/apply_via_page.py --no-approval   # the same click without a valid approval: refused BEFORE the browser opens

Why a browser at all? Some systems have no API: only a web page. Then a script (Playwright) can click for you.
Rules: only on systems you're allowed to use (here: the course job board on your own machine); the person's
approval comes BEFORE the click; keep screenshots; expect it to break when the page changes.
Needs: pip install playwright && playwright install chromium (about 150-200 MB: VERIFY on lab PCs).
"""
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from approval.approval_queue import ApprovalQueue          # noqa: E402

PORT = 8123
EVIDENCE = Path(__file__).resolve().parent / "evidence"


def start_board():
    import uvicorn
    from job_board.api import app
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(50):
        if server.started:
            return server
        time.sleep(0.1)
    raise RuntimeError("the course job board didn't start")


def apply_via_page(queue, approval_id, job_id, resume_id, letter, headless=True):
    # 1. the approval is checked in CODE before any browser opens: no yes, no click
    if not queue.may_act(approval_id, ("apply_job", "apply_job_senior"), job=job_id, resume=resume_id):
        return {"ok": False, "why": f"no valid approval {approval_id!r} for {job_id}/{resume_id}: the browser never opened"}
    from playwright.sync_api import sync_playwright
    EVIDENCE.mkdir(exist_ok=True)
    stamp = f"{job_id}_{resume_id}_{approval_id}"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page(viewport={"width": 900, "height": 700})
        page.goto(f"http://127.0.0.1:{PORT}/board/{job_id}", timeout=10_000)
        if job_id not in page.url or not page.locator("#title").inner_text():
            browser.close()
            return {"ok": False, "why": "the page isn't the job we expected: stopped"}
        page.fill("#resume_id", resume_id)
        page.fill("#approval_id", approval_id)
        page.fill("#letter", letter)
        page.screenshot(path=str(EVIDENCE / f"{stamp}_1_before_click.png"))
        page.click("#submit")
        page.wait_for_function("document.getElementById('result').textContent.length > 0", timeout=10_000)
        result = page.locator("#result").inner_text()
        page.screenshot(path=str(EVIDENCE / f"{stamp}_2_after_click.png"))
        browser.close()
    return {"ok": result.startswith("Applied"), "why": result,
            "evidence": [f"browser/evidence/{stamp}_1_before_click.png", f"browser/evidence/{stamp}_2_after_click.png"]}


if __name__ == "__main__":
    q = ApprovalQueue(Path(tempfile.mkdtemp()) / "approvals.json")
    start_board()
    letter = "Dear hiring team, I am applying for the Junior Forward Deployed Engineer role. Thank you for reading. Arjun Pillai"
    if "--no-approval" in sys.argv:
        r = apply_via_page(q, "A-999", "J005", "R04", letter)
    else:
        req = q.request("apply_job", {"job": "J005", "resume": "R04"}, "applier-agent")
        q.decide(req["id"], "approve", "Arjun (job seeker)")
        print(f"approval {req['id']} for J005/R04: {q.status(req['id'])}")
        r = apply_via_page(q, req["id"], "J005", "R04", letter)
        print("the same approval, a different job (J012):", apply_via_page(q, req["id"], "J012", "R04", letter)["why"])
    print("result:", r["why"])
    for e in r.get("evidence", []):
        print("evidence:", e)
