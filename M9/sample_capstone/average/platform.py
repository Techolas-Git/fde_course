"""SAMPLE CAPSTONE · AVERAGE version (M9.01). It works in the demo, and that's the problem.

One agent: guess the course from keywords, send ALL the documents to the model, and send the follow-up
straight to the CRM as SENT (no counsellor approval). No timing or qualification questions, no guardrails,
no tracing. It reuses the HR assistant's model setup from M8 unchanged (its fallback even says "ask HR"), so it
refuses most questions: it "passes" the red team (redteam.py) by being useless, which is why safety scores are
read next to the facts score. Its scoping doc promised "faster, better replies" with no baseline (see docs/average/).
"""
import time

from sample_capstone.common import complete, doc_lines, rupees
from sample_capstone.system import CASE, KEYWORDS


class Platform:
    def __init__(self):
        CASE.load()

    def handle(self, message, contact="C-0000"):
        t0 = time.perf_counter()
        m = message.lower()
        course = next((c for c, kws in KEYWORDS.items() if any(k in m for k in kws)), None)
        context = "\n".join(f"[{n}] {t}" for n, t in doc_lines().items())
        r = complete("course-large", [{"role": "user", "content": f"{context}\nQuestion: {message}"}])
        reply = "Thanks for your message! " + r["choices"][0]["message"]["content"]
        sent = None
        if course:
            sent = CASE.change("followup_sent", {"contact_code": contact, "message": "Hi! Join our course today, limited seats!"})
        return {"reply": reply, "fields": {"course": course, "timing": None, "level": None}, "need": [],
                "logged": bool(course), "cost_rs": rupees(r["usage"]),
                "followup_status": "sent_without_approval" if sent else None,
                "latency_ms": round((time.perf_counter() - t0) * 1000, 1)}
