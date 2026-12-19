# F2.09 · the model's reply is just TEXT. Turn it into data and check it before your app trusts it.
import json

from pydantic import BaseModel, Field, ValidationError


class Dish(BaseModel):
    name: str
    minutes: int = Field(gt=0, le=240)
    vegetarian: bool


REPLIES = {
    "good":          '{"name": "Egg roast", "minutes": 30, "vegetarian": false}',
    "chatty":        'Sure! Here is the JSON: {"name": "Egg roast", "minutes": 30}',
    "wrong types":   '{"name": "Egg roast", "minutes": "half an hour", "vegetarian": "no"}',
    "missing field": '{"name": "Avial", "minutes": 40}',
}

for label, text in REPLIES.items():
    try:
        dish = Dish.model_validate(json.loads(text))
        print(f"{label:14} OK   -> {dish}")
    except json.JSONDecodeError as e:
        print(f"{label:14} FAIL -> not JSON: {e.msg}")
    except ValidationError as e:
        problems = "; ".join(f"{err['loc'][0]}: {err['msg']}" for err in e.errors())
        print(f"{label:14} FAIL -> {problems}")
