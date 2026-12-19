# Recipe planner · DEMO STEP 2 (F2.09): ask the LLM for JSON, validate it, retry once.
# This file never imports FastAPI, so you can test it on its own.
import json
import os

from pydantic import ValidationError

from models import MealPlan, MealPlanRequest

MODEL = os.getenv("LLM_MODEL", "gemini-flash-latest")
MAX_TOKENS = 1500          # hard cap on the reply length = a cap on cost

SYSTEM_PROMPT = (
    "You are a meal planner for home cooks in Kerala. "
    "Reply with ONLY a JSON object, no other text, matching this shape: "
    '{"days": [{"day": 1, "breakfast": {"name": str, "uses": [str], "minutes": int}, '
    '"lunch": {...same...}, "dinner": {...same...}}], "shopping_list": [str]}'
)


class PlanError(Exception):
    """The model did not give us a valid plan, even after one retry."""


def make_client():
    # imported here so tests can run without the SDK or an API key
    from google import genai
    return genai.Client()   # reads GEMINI_API_KEY from the environment


def build_user_message(req: MealPlanRequest) -> str:
    needs = ", ".join(req.dietary_needs) or "none"
    return (f"Ingredients: {', '.join(req.ingredients)}. "
            f"Dietary needs: {needs}. Plan {req.days} day(s).")


def ask_model(client, user_text: str) -> str:
    resp = client.models.generate_content(
        model=MODEL,
        contents=user_text,
        config={                                   # a plain dict works, so this file needs no SDK import
            "system_instruction": SYSTEM_PROMPT,
            "max_output_tokens": MAX_TOKENS,
            "temperature": 0.4,
            "response_mime_type": "application/json",   # JSON mode: still validate, it can be wrong
            "thinking_config": {"thinking_level": "low"},
        },
    )
    u = resp.usage_metadata
    print(f"[usage] in={u.prompt_token_count} out={u.candidates_token_count}")
    return resp.text or ""


def parse_plan(text: str) -> MealPlan:
    return MealPlan.model_validate(json.loads(text))


def get_plan(req: MealPlanRequest, client=None) -> MealPlan:
    client = client or make_client()
    user_text = build_user_message(req)
    for attempt in (1, 2):                     # first try + ONE retry
        text = ask_model(client, user_text)
        try:
            return parse_plan(text)
        except (json.JSONDecodeError, ValidationError) as e:
            print(f"[attempt {attempt}] invalid reply: {type(e).__name__}")
            user_text += " Your last reply was not valid JSON for the shape. Reply with JSON only."
    raise PlanError("The meal planner could not produce a valid plan. Please try again.")
