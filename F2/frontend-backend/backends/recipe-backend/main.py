"""Ready-made recipe-planner backend (F2.05 mock).

F2.05: you only RUN this. It returns a weekly plan from a fixed list of recipes.
F2.06–F2.08: you write your own FastAPI backend and replace the fixed list with a real LLM call.

Start it:  ./run.sh      (or: uvicorn main:app --reload --port 8001)
Try it:    http://localhost:8001/docs
"""
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Recipe planner mock backend")

# CORS: which websites may call this API from a browser.
# The React dev server (Vite) runs on http://localhost:5173.
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_methods=["*"],
    allow_headers=["*"],
)

RECIPES = [
    {"id": 1, "name": "Vegetable stew", "diet": "vegan", "minutes": 30, "ingredients": ["potato", "carrot", "coconut milk", "onion"]},
    {"id": 2, "name": "Kadala curry", "diet": "vegan", "minutes": 45, "ingredients": ["black chickpeas", "coconut", "onion"]},
    {"id": 3, "name": "Avial", "diet": "veg", "minutes": 40, "ingredients": ["drumstick", "carrot", "coconut", "curd"]},
    {"id": 4, "name": "Sambar", "diet": "vegan", "minutes": 40, "ingredients": ["toor dal", "drumstick", "tomato", "onion"]},
    {"id": 5, "name": "Cabbage thoran", "diet": "vegan", "minutes": 20, "ingredients": ["cabbage", "coconut", "mustard seeds"]},
    {"id": 6, "name": "Moru curry", "diet": "veg", "minutes": 15, "ingredients": ["curd", "turmeric", "green chilli"]},
    {"id": 7, "name": "Paneer butter masala", "diet": "veg", "minutes": 35, "ingredients": ["paneer", "tomato", "butter", "onion"]},
    {"id": 8, "name": "Egg roast", "diet": "non-veg", "minutes": 35, "ingredients": ["egg", "onion", "tomato"]},
    {"id": 9, "name": "Fish moilee", "diet": "non-veg", "minutes": 30, "ingredients": ["fish", "coconut milk", "onion"]},
    {"id": 10, "name": "Chicken curry", "diet": "non-veg", "minutes": 50, "ingredients": ["chicken", "onion", "tomato", "coconut"]},
    {"id": 11, "name": "Lemon rice", "diet": "vegan", "minutes": 20, "ingredients": ["rice", "lemon", "peanuts"]},
    {"id": 12, "name": "Tomato rasam", "diet": "vegan", "minutes": 25, "ingredients": ["tomato", "tamarind", "pepper"]},
]

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# Which recipes each diet may eat: vegans eat only vegan dishes; vegetarians eat veg + vegan.
ALLOWED = {
    "vegan": {"vegan"},
    "veg": {"veg", "vegan"},
    "non-veg": {"veg", "vegan", "non-veg"},
    "any": {"veg", "vegan", "non-veg"},
}


class PlanRequest(BaseModel):
    ingredients: list[str]
    diet: str = "any"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/recipes")
def list_recipes():
    return RECIPES


@app.post("/plan")
def make_plan(req: PlanRequest):
    if req.diet not in ALLOWED:
        raise HTTPException(status_code=400, detail=f"diet must be one of {sorted(ALLOWED)}")
    have = {i.strip().lower() for i in req.ingredients if i.strip()}
    if not have:
        raise HTTPException(status_code=400, detail="Give at least one ingredient")
    options = [r for r in RECIPES if r["diet"] in ALLOWED[req.diet]]
    # Most matching ingredients first; then the quicker dish. sorted() is stable, so ties keep list order.
    options.sort(key=lambda r: (-len(have & set(r["ingredients"])), r["minutes"]))
    days = []
    for i, day in enumerate(DAYS):
        recipe = options[i % len(options)]
        uses = [x for x in recipe["ingredients"] if x in have]
        days.append({"day": day, "recipe": recipe, "uses": uses})
    return {"days": days, "note": "Mock plan from a fixed recipe list. F2.09 replaces this with an LLM."}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
