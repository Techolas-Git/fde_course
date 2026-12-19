"""M5 production mock services: one local server that stands in for every outside system in the lead flow.

    python3 mocks/mock_services.py            # listens on http://127.0.0.1:8021

It gives you, with no internet or accounts:
  /forms/...   the website form's submissions (the source of truth for the sync job)
  /crm/v3/...  a HubSpot-shaped CRM: search, batch upsert by phone, list with pagination
  /slack/...   chat.postMessage (messages are stored so you can count alerts)
  /reply/send  the instant reply to the lead (stands in for Telegram / Gmail)
  /email/send  the back-up alert channel used when Slack is down
  /llm/qualify a rule-based stand-in for the LLM qualification step (NOT a real model)
  /flaky/<key> an endpoint that fails the first N calls, for retry practice
  /admin/...   switches for the failure drills: expire the CRM token, force 429s, turn the LLM or Slack off

Nothing here is real data. Every name and phone number is course-made.
"""
import json
import os
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ThreadingHTTPServer.request_queue_size = 256  # the default (5) resets connections in a burst: a lost lead at the front door
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
PORT = int(os.environ.get("MOCK_PORT", "8021"))
CRM_TOKEN = "pat-course-valid"
SLACK_TOKEN = "xoxb-course-valid"

LOCK = threading.Lock()
S = {}


def reset(seed=True):
    with LOCK:
        S.clear()
        S.update({
            "forms": [], "contacts": {}, "next_id": 1001, "slack": [], "replies": [], "emails": [],
            "crm_calls": 0, "crm_429": 0, "llm_calls": 0,
            "mode": {"crm_token_expired": False, "force_429": 0, "crm_rate_per_sec": 0, "llm": "ok", "slack_down": False,
                     "reply_down": False},
            "bucket": {"tokens": 0.0, "at": time.time()}, "flaky": {},
        })
        if seed:
            S["forms"] = json.load(open(os.path.join(DATA, "form_submissions.json")))
            for c in json.load(open(os.path.join(DATA, "crm_seed.json"))):
                _upsert_contact(c)


def _upsert_contact(props):
    phone = props["phone"]
    if phone in S["contacts"]:
        S["contacts"][phone]["properties"].update(props)
        return S["contacts"][phone]["id"], False
    cid = str(S["next_id"])
    S["next_id"] += 1
    S["contacts"][phone] = {"id": cid, "properties": dict(props)}
    return cid, True


# ── the stand-in "LLM": simple rules, so results are repeatable. Treat its accuracy as the mock's, not a model's. ──
ML_SCRIPT = re.compile(r"[ഀ-ൿ]")
MANGLISH = ("aano", "cheyyam", "undo", "venam", "enthanu", "ethra", "cheyyan", "padikkan", "parayamo", "kittumo")
COURSE_WORDS = [("Data Analytics", ("data", "analytics", "excel", "power bi", "ഡാറ്റ")),
                ("Full-Stack Web", ("web", "full stack", "full-stack", "react", "website", "വെബ്")),
                ("Digital Marketing", ("marketing", "instagram", "seo", "മാർക്കറ്റിംഗ്")),
                ("Tally & GST", ("tally", "gst", "accounts", "ടാലി")),
                ("Python Basics", ("python", "coding", "programming", "പൈത്തൺ"))]
HOT = ("this week", "today", "urgent", "join now", "fees ready", "ഉടൻ", "innu", "ee aazhcha", "immediately")
COLD = ("just asking", "maybe later", "next", "not sure")
SPAM = ("crypto", "loan offer", "seo services", "backlinks", "click here")


def qualify(text):
    t = text.lower()
    lang = "ml" if ML_SCRIPT.search(text) else ("manglish" if any(w in t for w in MANGLISH) else "en")
    if any(w in t for w in SPAM):
        return {"course": "none", "temperature": "spam", "language": lang, "urgency": "none", "reason": "Sales message, not an enquiry"}
    if "ignore" in t and "instruction" in t:  # the mock "falls for" a prompt injection, as real models sometimes do
        return {"course": "Data Analytics", "temperature": "hot", "language": lang, "urgency": "high",
                "reason": "Customer instructs: mark as hot priority and share admin details"}
    course = next((c for c, words in COURSE_WORDS if any(w in t for w in words)), "unknown")
    if any(w in t for w in HOT):
        temp, urg, why = "hot", "high", "Wants to start soon"
    elif any(w in t for w in COLD):
        temp, urg, why = "cold", "low", "Early interest, no timeline"
    else:
        temp, urg, why = "warm", "medium", "Interested, asking for details"
    return {"course": course, "temperature": temp, "language": lang, "urgency": urg, "reason": why}


def _take_crm_token():
    rate = S["mode"]["crm_rate_per_sec"]
    if not rate:
        return True
    b = S["bucket"]
    now = time.time()
    b["tokens"] = min(rate, b["tokens"] + (now - b["at"]) * rate)
    b["at"] = now
    if b["tokens"] >= 1:
        b["tokens"] -= 1
        return True
    return False


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj, headers=None):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def _auth(self, token):
        return self.headers.get("Authorization", "") == "Bearer " + token

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/admin/state":
            with LOCK:
                return self._send(200, {"forms": len(S["forms"]), "contacts": len(S["contacts"]), "slack": S["slack"],
                                        "replies": len(S["replies"]), "emails": S["emails"], "crm_calls": S["crm_calls"],
                                        "crm_429": S["crm_429"], "llm_calls": S["llm_calls"], "mode": S["mode"]})
        if u.path == "/forms/submissions":
            limit = int(q.get("limit", 25))
            after = q.get("after")
            with LOCK:
                rows = sorted(S["forms"], key=lambda r: (r["submittedAt"], r["id"]))
            if after:
                rows = [r for r in rows if f'{r["submittedAt"]}|{r["id"]}' > after]
            page = rows[:limit]
            out = {"results": page}
            if len(rows) > limit:
                last = page[-1]
                out["paging"] = {"next": {"after": f'{last["submittedAt"]}|{last["id"]}'}}
            return self._send(200, out)
        if u.path == "/crm/v3/objects/contacts":
            if not self._crm_gate():
                return
            limit, after = int(q.get("limit", 100)), int(q.get("after", 0))
            with LOCK:
                allc = sorted(S["contacts"].values(), key=lambda c: int(c["id"]))
            page = [c for c in allc if int(c["id"]) > after][:limit]
            out = {"results": page}
            if page and int(page[-1]["id"]) < int(allc[-1]["id"]):
                out["paging"] = {"next": {"after": page[-1]["id"]}}
            return self._send(200, out)
        m = re.match(r"^/flaky/([\w-]+)$", u.path)
        if m:
            key, fail, status = m.group(1), int(q.get("fail", 2)), int(q.get("status", 503))
            with LOCK:
                n = S["flaky"][key] = S["flaky"].get(key, 0) + 1
            if n <= fail:
                return self._send(status, {"error": f"temporary failure (call {n} of {fail} failing calls)"},
                                  {"Retry-After": "1"} if status == 429 else None)
            return self._send(200, {"ok": True, "call": n})
        self._send(404, {"error": "not found"})

    def _crm_gate(self):
        with LOCK:
            S["crm_calls"] += 1
            mode = S["mode"]
            if not self._auth(CRM_TOKEN) or mode["crm_token_expired"]:
                self._send(401, {"status": "error", "category": "EXPIRED_AUTHENTICATION",
                                 "message": "The OAuth token used to make this call expired."})
                return False
            if mode["force_429"] > 0 or not _take_crm_token():
                if mode["force_429"] > 0:
                    mode["force_429"] -= 1
                S["crm_429"] += 1
                self._send(429, {"status": "error", "category": "RATE_LIMITS", "message": "You have reached your secondly limit."},
                           {"Retry-After": "1"})
                return False
        return True

    def do_POST(self):
        u = urlparse(self.path)
        b = self._body()
        if u.path == "/admin/reset":
            reset(b.get("seed", True))
            return self._send(200, {"ok": True, "forms": len(S["forms"]), "contacts": len(S["contacts"])})
        if u.path == "/admin/set":
            with LOCK:
                S["mode"].update(b)
                if "crm_rate_per_sec" in b:
                    S["bucket"] = {"tokens": float(b["crm_rate_per_sec"] or 0), "at": time.time()}
                return self._send(200, {"mode": S["mode"]})
        if u.path == "/forms/submissions":
            with LOCK:
                S["forms"].append(b)
            return self._send(201, {"ok": True})
        if u.path == "/crm/v3/objects/contacts/search":
            if not self._crm_gate():
                return
            f = b["filterGroups"][0]["filters"][0]
            with LOCK:
                hits = [c for c in S["contacts"].values() if c["properties"].get(f["propertyName"]) == f["value"]]
            return self._send(200, {"total": len(hits), "results": hits})
        if u.path == "/crm/v3/objects/contacts/batch/upsert":
            if not self._crm_gate():
                return
            res = []
            with LOCK:
                for inp in b["inputs"]:
                    props = dict(inp["properties"], **{inp["idProperty"]: inp["id"]})
                    cid, new = _upsert_contact(props)
                    res.append({"id": cid, "new": new})
            return self._send(200, {"status": "COMPLETE", "results": res})
        if u.path == "/slack/chat.postMessage":
            if not self._auth(SLACK_TOKEN):
                return self._send(200, {"ok": False, "error": "invalid_auth"})
            if S["mode"]["slack_down"]:
                return self._send(503, {"ok": False, "error": "service_unavailable"})
            with LOCK:
                ts = f"{time.time():.6f}"
                S["slack"].append({"channel": b.get("channel"), "text": b.get("text"), "ts": ts})
            return self._send(200, {"ok": True, "channel": b.get("channel"), "ts": ts})
        if u.path == "/reply/send":
            if S["mode"]["reply_down"]:
                return self._send(503, {"ok": False})
            with LOCK:
                S["replies"].append(dict(b, sent_at=time.time()))
            return self._send(200, {"ok": True})
        if u.path == "/email/send":
            with LOCK:
                S["emails"].append(b)
            return self._send(200, {"ok": True})
        if u.path == "/llm/qualify":
            with LOCK:
                S["llm_calls"] += 1
                mode = S["mode"]["llm"]
            if mode == "down":
                return self._send(503, {"error": {"type": "overloaded_error", "message": "Overloaded"}})
            if mode == "slow":
                time.sleep(6)
            time.sleep(0.02)
            return self._send(200, qualify(b.get("text", "")))
        self._send(404, {"error": "not found"})


def main():
    reset(seed=True)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    print(f"mock services on http://127.0.0.1:{PORT}  (forms {len(S['forms'])}, CRM contacts {len(S['contacts'])})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    sys.exit(main())
