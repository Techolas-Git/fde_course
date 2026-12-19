"""Ask the LLM for a plan, validate it, retry once, then fail with a friendly message."""
import json

from pydantic import ValidationError

from planner.models import CareerPlan, Profile

SYSTEM_PROMPT = (
    "You are a careful career adviser for freshers in India. Reply ONLY with JSON: "
    '{"target_roles": [..], "skill_gaps": [..], "roadmap": [{"days": "1-30", "focus": ".."}, ..]}. '
    "The roadmap must cover days 1-90. Do not promise jobs or salaries."
)

FRIENDLY_ERROR = "Sorry, we couldn't make your plan right now. Please try again in a minute."


class PlannerError(Exception):
    pass


def make_plan(profile: Profile, call_llm) -> CareerPlan:
    """call_llm(system, user) -> str. Passed in, so tests can use a fake instead of the real API."""
    user = profile.model_dump_json()
    for attempt in (1, 2):
        raw = call_llm(SYSTEM_PROMPT, user)
        try:
            return CareerPlan.model_validate(json.loads(raw))
        except (json.JSONDecodeError, ValidationError):
            continue  # retry once
    raise PlannerError(FRIENDLY_ERROR)
