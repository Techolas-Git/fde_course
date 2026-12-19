# API test with the LLM call replaced.   Run:  pytest -q test_api.py
from fastapi.testclient import TestClient

import llm
import main
from models import MealPlan

client = TestClient(main.app)
MEAL = {"name": "Idiyappam", "uses": ["rice"], "minutes": 25}


def test_plan_endpoint(monkeypatch):
    fake = MealPlan.model_validate({"days": [{"day": 1, "breakfast": MEAL, "lunch": MEAL, "dinner": MEAL}]})
    monkeypatch.setattr(llm, "get_plan", lambda req: fake)
    r = client.post("/plan", json={"ingredients": ["rice"], "days": 1})
    assert r.status_code == 200
    assert r.json()["days"][0]["lunch"]["name"] == "Idiyappam"


def test_plan_error_is_502(monkeypatch):
    def boom(req):
        raise llm.PlanError("no plan")
    monkeypatch.setattr(llm, "get_plan", boom)
    r = client.post("/plan", json={"ingredients": ["rice"]})
    assert r.status_code == 502


def test_empty_ingredients_is_422():
    r = client.post("/plan", json={"ingredients": []})
    assert r.status_code == 422
