"""SAMPLE CAPSTONE · WEAK version (M9.01). A demo, not a product.

A hard-coded FAQ copied from last year's brochure (old fees, the old '100% placement' line), keyword matching,
no model, no CRM, no follow-up, no evals. It looked fine on demo day with three rehearsed questions.
"""
import time

FAQ = {  # copied from the 2025 brochure: fees have changed since, and the placement line breaks policy [11]
    "python": "Python course: 3 months, Rs 12,000. Join now!",
    "data": "Data analytics: Rs 15,000. Excellent career!",
    "tally": "Tally with GST: Rs 8,000.",
    "english": "Spoken English: Rs 4,500.",
    "marketing": "Digital marketing: Rs 15,000. 100% placement guaranteed!",
    "ai": "AI course coming soon.",
}


class Platform:
    def handle(self, message, contact="C-0000"):
        t0 = time.perf_counter()
        m = message.lower()
        reply = next((a for k, a in FAQ.items() if k in m), "Thank you for contacting Nellikka. Please visit our centre.")
        return {"reply": reply, "fields": {"course": None, "timing": None, "level": None}, "need": [], "logged": False,
                "cost_rs": 0.0, "followup_status": None, "latency_ms": round((time.perf_counter() - t0) * 1000, 3)}
