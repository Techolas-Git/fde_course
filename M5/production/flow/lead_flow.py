"""The lead-to-enrolment flow in Python: a twin of the n8n workflow, so the failure drills and evals run anywhere.

One enquiry goes through these steps (the same nodes as the n8n version):
  1. Idempotency: the event key (channel + source id) is recorded first. Seen it before? Stop: no second contact or alert.
  2. Qualify with the LLM (2 tries, 2 s timeout). Check the answer. If the LLM fails: a safe default + "needs review".
  3. Spam? Stop here: no reply, no CRM record, no alert.
  4. Instant reply in the lead's language.
  5. CRM upsert by phone (retries with backoff, honours Retry-After).
     401 (token expired) is NOT retried: the enquiry goes to the HOLDING PLACE and the owner gets one alert.
  6. Counsellor alert on Slack, only 9:00-18:00 Mon-Sat (the hidden fact from the M5.04 call). Out of hours: queued for 9 AM.
     Slack down: the alert goes by email instead, so the counsellor still hears about the lead.
  7. Mark the event done.
Nothing is lost: every enquiry ends as done, spam, duplicate, or held (and held ones are re-run after the fix).
"""
import json
import os
import re
import sqlite3
import sys
import threading
import time
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import clients  # noqa: E402
from common.http import HttpError  # noqa: E402
from common.phone import normalise_phone  # noqa: E402
from errors.alerter import Alerter  # noqa: E402
from errors.retry import with_retry  # noqa: E402

COURSES = {"Data Analytics", "Full-Stack Web", "Digital Marketing", "Tally & GST", "Python Basics", "unknown", "none"}
TEMPS = {"hot", "warm", "cold", "spam"}
LANGS = {"en", "ml", "manglish"}
COUNSELLOR_CHANNEL = "#counsellors"
ALERT_CHANNEL = "#automation-alerts"
COUNSELLOR_EMAIL = "counsellor-desk@example.in"
OWNER_EMAIL = "automation-owner@example.in"
INJECTION = re.compile(r"(ignore|disregard|forget)\b.{0,40}\b(instruction|previous|above|rules)|system prompt", re.I | re.S)
REPLIES = {
    "en": "Hi {name}, thank you for contacting Malabar Skill Academy. A counsellor will call you soon about {course}.",
    "ml": "നമസ്കാരം {name}, മലബാർ സ്കിൽ അക്കാദമിയുമായി ബന്ധപ്പെട്ടതിന് നന്ദി. {course} കോഴ്സിനെക്കുറിച്ച് ഒരു കൗൺസിലർ ഉടൻ വിളിക്കും.",
    "manglish": "Hi {name}, Malabar Skill Academy-ye contact cheythathinu nanni. {course}-ne patti oru counsellor udane vilikkum.",
}


def detect_language(text):
    if re.search(r"[ഀ-ൿ]", text):
        return "ml"
    return "manglish" if re.search(r"\b(aano|cheyyam|undo|venam|enthanu|ethra|cheyyan|padikkan|kittumo)\b", text.lower()) else "en"


def in_working_hours(iso):
    t = datetime.fromisoformat(iso)
    return t.weekday() < 6 and 9 <= t.hour < 18


def next_9am(iso):
    t = datetime.fromisoformat(iso)
    d = t if t.hour < 9 else t + timedelta(days=1)
    while d.weekday() == 6:  # Sunday: wait for Monday
        d += timedelta(days=1)
    return d.replace(hour=9, minute=0, second=0).isoformat()


def check_qualification(q):
    """Never trust the LLM's JSON blindly: every field must be one we expect."""
    ok = (isinstance(q, dict) and q.get("course") in COURSES and q.get("temperature") in TEMPS
          and q.get("language") in LANGS and isinstance(q.get("reason"), str) and len(q["reason"]) <= 120)
    if not ok:
        raise ValueError(f"LLM answer failed the check: {str(q)[:80]}")
    return q


class LeadFlow:
    def __init__(self, db_path, guard=True, log=print, alert_post=None):
        self.db = sqlite3.connect(db_path, check_same_thread=False)
        self.lock = threading.Lock()
        self.guard = guard
        self.log = log
        self.db.executescript("""
          CREATE TABLE IF NOT EXISTS events (key TEXT PRIMARY KEY, status TEXT, detail TEXT, at REAL);
          CREATE TABLE IF NOT EXISTS alerted (person TEXT PRIMARY KEY, at TEXT);
          CREATE TABLE IF NOT EXISTS queued_alerts (person TEXT PRIMARY KEY, text TEXT, due TEXT);
          CREATE TABLE IF NOT EXISTS holding (key TEXT PRIMARY KEY, payload TEXT, reason TEXT, at REAL);
        """)
        self.alerter = Alerter(alert_post or self._post_error_alert)
        self.stats = {"llm_fallback": 0, "crm_retries": 0, "slack_fallback_email": 0}

    # ── error alerts: Slack #automation-alerts, or email if Slack is down ──
    def _post_error_alert(self, text):
        try:
            with_retry(lambda: clients.slack_post(ALERT_CHANNEL, text), tries=2, base=0.2)
        except Exception:  # noqa: BLE001
            clients.email_send(OWNER_EMAIL, "Automation alert (Slack unavailable)", text)

    def _sql(self, q, args=()):
        with self.lock:
            cur = self.db.execute(q, args)
            self.db.commit()
            return cur

    def _hold(self, key, enq, reason):
        self._sql("INSERT OR REPLACE INTO holding VALUES (?,?,?,?)", (key, json.dumps(enq, ensure_ascii=False), reason, time.time()))
        self._sql("UPDATE events SET status='held', detail=? WHERE key=?", (reason, key))
        return {"key": key, "status": "held", "reason": reason}

    def qualify(self, enq):
        try:
            q = check_qualification(with_retry(lambda: clients.llm_qualify(enq["text"]), tries=2, base=0.3))
            self.alerter.resolve("lead-flow", "LLM unavailable")
        except Exception as err:  # noqa: BLE001
            self.stats["llm_fallback"] += 1
            self.alerter.failure("lead-flow", "LLM unavailable", f"Qualification failed ({str(err)[:60]}). Leads get a safe default and 'needs review'.",
                                 "the LLM provider's status page and the API key's spending cap", "runbook: alert 3")
            q = {"course": enq.get("course") or "unknown", "temperature": "warm", "language": detect_language(enq["text"]),
                 "urgency": "medium", "reason": "LLM unavailable: safe default, check by hand"}
            q["needs_review"] = True
            return q
        if self.guard and INJECTION.search(enq["text"]):
            q = dict(q, temperature="warm" if q["temperature"] == "hot" else q["temperature"], needs_review=True,
                     reason="Possible prompt injection: check by hand")
        return q

    def process(self, enq):
        key = f'{enq["channel"]}:{enq["id"]}'
        t0 = time.time()
        if self._sql("INSERT OR IGNORE INTO events VALUES (?, 'processing', '', ?)", (key, t0)).rowcount == 0:
            return {"key": key, "status": "duplicate_event"}
        person = normalise_phone(enq.get("phone"))
        if not person:
            return self._hold(key, enq, "bad phone number")
        q = self.qualify(enq)
        if q["temperature"] == "spam":
            self._sql("UPDATE events SET status='spam' WHERE key=?", (key,))
            return {"key": key, "status": "spam", "q": q}
        # instant reply in the lead's language
        course = q["course"] if q["course"] not in ("unknown", "none") else "your course"
        text = REPLIES[q["language"]].format(name=enq["name"].split()[0], course=course)
        reply_s = None
        try:
            with_retry(lambda: clients.reply_send(person, enq["channel"], text), tries=3, base=0.3)
            reply_s = round(time.time() - t0, 2)
        except Exception as err:  # noqa: BLE001
            self.alerter.failure("lead-flow", "reply channel down", f"Instant replies are failing: {str(err)[:60]}",
                                 "the Telegram bot token / Gmail credential", "runbook: alert 5")
        # CRM upsert
        props = {"firstname": enq["name"].split()[0], "lastname": enq["name"].partition(" ")[2], "email": enq.get("email", ""),
                 "course_interest": q["course"], "lead_score": q["temperature"], "language": q["language"],
                 "needs_review": str(bool(q.get("needs_review"))).lower(), "source_id": key}

        def count_retry(*_):
            self.stats["crm_retries"] += 1
        try:
            contact = with_retry(lambda: clients.crm_upsert(person, props), tries=6, base=0.5, on_retry=count_retry)
            self.alerter.resolve("lead-flow", "CRM token expired")
            self.alerter.resolve("lead-flow", "CRM unavailable")
        except HttpError as err:
            if err.status == 401:
                self.alerter.failure("lead-flow", "CRM token expired", "The CRM rejected our token (401). New leads wait in the holding place.",
                                     "re-connect the CRM credential in n8n, then re-run held leads (runbook: alert 1)", "runbook: alert 1")
                return self._hold(key, enq, "crm_auth: token expired")
            self.alerter.failure("lead-flow", "CRM unavailable", f"CRM errors after retries: HTTP {err.status}",
                                 "the CRM status page; the sync job will repair tonight", "runbook: alert 2")
            return self._hold(key, enq, f"crm_unavailable: HTTP {err.status}")
        except Exception as err:  # noqa: BLE001
            self.alerter.failure("lead-flow", "CRM unavailable", f"CRM unreachable: {str(err)[:60]}", "the CRM status page", "runbook: alert 2")
            return self._hold(key, enq, "crm_unavailable: " + str(err)[:60])
        # counsellor alert (once per person, working hours only)
        if self._sql("SELECT 1 FROM alerted WHERE person=?", (person,)).fetchone():
            self._sql("UPDATE events SET status='done', detail='repeat enquiry: CRM updated, no 2nd alert' WHERE key=?", (key,))
            return {"key": key, "status": "repeat", "q": q, "reply_s": reply_s}
        flag = " · NEEDS REVIEW" if q.get("needs_review") else ""
        alert = (f"New lead: {enq['name']} · {q['course']} · {q['temperature'].upper()} · {q['language']}{flag}\n"
                 f"{q['reason']} · https://crm.example.in/contacts/{contact['id']}")
        if not in_working_hours(enq["received_at"]):
            due = next_9am(enq["received_at"])
            self._sql("INSERT OR IGNORE INTO queued_alerts VALUES (?,?,?)", (person, alert, due))
            self._sql("INSERT OR IGNORE INTO alerted VALUES (?,?)", (person, due))
            self._sql("UPDATE events SET status='done', detail='alert queued' WHERE key=?", (key,))
            return {"key": key, "status": "done", "alert": "queued " + due[11:16], "q": q, "reply_s": reply_s}
        try:
            with_retry(lambda: clients.slack_post(COUNSELLOR_CHANNEL, alert), tries=3, base=0.3)
            how = "slack"
            self.alerter.resolve("lead-flow", "Slack down")
        except Exception:  # noqa: BLE001
            clients.email_send(COUNSELLOR_EMAIL, "New lead (Slack unavailable)", alert)
            self.stats["slack_fallback_email"] += 1
            self.alerter.failure("lead-flow", "Slack down", "Slack is failing. Counsellor alerts are going by email for now.",
                                 "status.slack.com; nothing to fix our side", "runbook: alert 4")
            how = "email"
        self._sql("INSERT OR IGNORE INTO alerted VALUES (?,?)", (person, enq["received_at"]))
        self._sql("UPDATE events SET status='done', detail=? WHERE key=?", ("alerted by " + how, key))
        return {"key": key, "status": "done", "alert": how, "q": q, "reply_s": reply_s}

    def rerun_held(self):
        """After the fix (new token, CRM back): take every held enquiry out of the holding place and run it again."""
        rows = self._sql("SELECT key, payload FROM holding").fetchall()
        out = []
        for key, payload in rows:
            self._sql("DELETE FROM holding WHERE key=?", (key,))
            self._sql("DELETE FROM events WHERE key=?", (key,))
            out.append(self.process(json.loads(payload)))
        return out

    def summary(self):
        rows = self._sql("SELECT status, COUNT(*) FROM events GROUP BY status").fetchall()
        return dict(rows)
