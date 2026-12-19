"""The deployable app's guardrails (M6.20): rate limit, spending cap, streaming. Run: python3 -m pytest -q tests"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "city_guide"))
os.environ.setdefault("RATE_LIMIT_PER_MIN", "3")
os.environ.setdefault("SPEND_CAP_RS", "0.01")
from fastapi.testclient import TestClient
import app as appmod
sys.modules.pop("common", None)          # city_guide/common.py and retrieval/common.py share a name: let the next test load its own
sys.path.remove(os.path.join(HERE, "..", "city_guide"))

client = TestClient(appmod.app)


def setup_function():
    appmod.seen.clear()
    appmod.spend.update(day=None, rs=0.0)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["rate_limit_per_min"] == 3


def test_rate_limit_after_three_questions():
    codes = [client.get("/ask", params={"q": "Is the ferry running at 4 pm?"}).status_code for _ in range(4)]
    assert codes[:3] == [200, 200, 200] and codes[3] == 429


def test_spending_cap_stops_answers():
    appmod.spend.update(day=appmod.today(), rs=0.02)
    r = client.get("/ask", params={"q": "Entry fee for kids?"})
    assert r.status_code == 503 and "WhatsApp" in r.json()["answer"]


def test_plan_streams_line_by_line():
    r = client.get("/plan", params={"q": "Friday, 2 adults, budget Rs 1,500, history"})
    lines = [l for l in r.text.splitlines() if l]
    assert r.status_code == 200 and len(lines) >= 3 and lines[0].startswith("{")
