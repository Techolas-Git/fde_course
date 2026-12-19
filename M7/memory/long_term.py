"""M7.02 · Long-term memory in PostgreSQL: what the agent remembers about a user ACROSS sessions.

    python3 memory/long_term.py demo        # two sessions, a refused memory, then "delete my data"
    python3 memory/long_term.py show anu    # what is stored for a user

Rules (also on IG615):
  * store small, useful facts the user agreed to (topics, preferences), with where they came from and when
  * NEVER store personal data the task doesn't need: phone numbers, emails, addresses, ID numbers (Aadhaar, PAN),
    health or money details -> refused here, in code
  * the user can SEE everything stored and DELETE it (India's DPDP Act gives them that right)
Connects with DATABASE_URL (default: the local PostgreSQL as your user).
"""
import os
import re
import sys
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

NEVER = {
    "phone number": r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)",
    "email address": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "Aadhaar number": r"(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)",
    "PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b",
    "home address": r"(?i)\b(house|flat|h\.?no|door)\s*(no\.?|number)?\s*\d+",
    "health detail": r"(?i)\b(diabet|pregnan|blood pressure|surgery|depress)",
}


def why_not(value):
    for what, pat in NEVER.items():
        if re.search(pat, value):
            return what
    return ""


class LongTermMemory:
    def __init__(self, dsn=None):
        self.db = psycopg.connect(dsn or os.getenv("DATABASE_URL", ""), autocommit=True)
        self.db.execute("""CREATE TABLE IF NOT EXISTS agent_memory (
            id serial PRIMARY KEY, user_id text NOT NULL, kind text NOT NULL, value text NOT NULL,
            source text NOT NULL, created_at timestamptz DEFAULT now(), UNIQUE (user_id, kind, value))""")

    def remember(self, user, kind, value, source):
        bad = why_not(value)
        if bad:
            return f"REFUSED: looks like a {bad}; the agent does not need it"
        self.db.execute("INSERT INTO agent_memory (user_id, kind, value, source) VALUES (%s,%s,%s,%s) "
                        "ON CONFLICT DO NOTHING", (user, kind, value, source))
        return f"stored {kind}: {value}"

    def recall(self, user, kind=None):
        q = "SELECT kind, value FROM agent_memory WHERE user_id=%s" + (" AND kind=%s" if kind else "") + " ORDER BY id"
        return self.db.execute(q, (user, kind) if kind else (user,)).fetchall()

    def show(self, user):
        rows = self.db.execute("SELECT kind, value, source, to_char(created_at, 'YYYY-MM-DD') FROM agent_memory "
                               "WHERE user_id=%s ORDER BY id", (user,)).fetchall()
        return rows

    def forget_all(self, user):
        return self.db.execute("DELETE FROM agent_memory WHERE user_id=%s", (user,)).rowcount


def demo():
    from agent_loop.from_scratch import run_agent
    mem = LongTermMemory()
    mem.forget_all("anu")
    print("SESSION 1  (user anu)")
    q1 = "Is rooftop solar worth it for a 3-bedroom home in Kochi?"
    r = run_agent(q1, verbose=False)
    print(f"  asked: {q1}\n  answered in {r['steps']} steps")
    for kind, value, src in [("topic", "rooftop solar", "asked in session 1"),
                             ("preference", "short answers, in English", "said in session 1"),
                             ("contact", "call me on 98470 12345", "said in session 1"),
                             ("address", "House no 14, Kakkanad", "said in session 1")]:
        print("  remember:", mem.remember("anu", kind, value, src))
    print("\nSESSION 2  (a new day: the conversation is gone, the memory is not)")
    topics = [v for _, v in mem.recall("anu", "topic")]
    prefs = [v for _, v in mem.recall("anu", "preference")]
    print(f"  recalled topics: {topics} · preferences: {prefs}")
    q2 = f"What should I check before I put {topics[0]} on an old roof?"
    r = run_agent(q2, verbose=False)
    import textwrap
    print(f"  the agent searches for the remembered topic: {q2}")
    print(textwrap.fill(r["answer"].split("\nSources:")[0], 104, initial_indent="  -> ", subsequent_indent="     "))
    print("\n'Show me what you remember about me'")
    for row in mem.show("anu"):
        print("  ", " | ".join(row))
    print("\n'Delete my data'")
    print(f"  deleted {mem.forget_all('anu')} rows; now stored: {mem.recall('anu')}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["show"]:
        for row in LongTermMemory().show(sys.argv[2]):
            print(" | ".join(row))
    else:
        demo()
