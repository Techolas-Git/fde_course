# F2.09 · if the reply is invalid: retry ONCE, then show a clear error. Never loop forever (cost!).
import json
from types import SimpleNamespace

from pydantic import BaseModel, ValidationError


class Dish(BaseModel):
    name: str
    minutes: int


class FakeClient:
    """Stands in for the real SDK so this runs offline. Replies come from a list."""
    def __init__(self, replies):
        self.replies, self.calls, self.messages = list(replies), 0, self

    def create(self, **kw):
        self.calls += 1
        return SimpleNamespace(content=[SimpleNamespace(text=self.replies.pop(0))])


def get_dish(client, question: str) -> Dish:
    prompt = question
    for attempt in (1, 2):
        text = client.messages.create(model="any", max_tokens=200, messages=[
            {"role": "user", "content": prompt}]).content[0].text
        try:
            return Dish.model_validate(json.loads(text))
        except (json.JSONDecodeError, ValidationError):
            print(f"  attempt {attempt}: invalid reply")
            prompt = question + " Reply with JSON only: {\"name\": str, \"minutes\": int}"
    raise RuntimeError("Sorry, we couldn't get a recipe right now. Please try again.")


for label, replies in {
    "valid first time": ['{"name": "Kappa and fish curry", "minutes": 50}'],
    "valid on retry":   ["Here you go!", '{"name": "Upma", "minutes": 15}'],
    "invalid twice":    ["Here you go!", '{"name": "Upma"}'],
}.items():
    client = FakeClient(replies)
    print(label)
    try:
        print("  ->", get_dish(client, "Suggest a dish."), f"(calls: {client.calls})")
    except RuntimeError as e:
        print("  -> ERROR:", e, f"(calls: {client.calls})")
