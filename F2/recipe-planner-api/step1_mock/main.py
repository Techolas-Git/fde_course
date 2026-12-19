# Recipe planner · DEMO STEP 1 (F2.06): /plan returns mock data
# Run:  uvicorn main:app --reload    The F2.05 React app calls POST /plan
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from models import DayPlan, Meal, MealPlan, MealPlanRequest

app = FastAPI(title="AI Recipe Planner")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])

MOCK_DAY = DayPlan(
    day=1,
    breakfast=Meal(name="Puttu and kadala curry", uses=["rice flour", "chickpeas"], minutes=40),
    lunch=Meal(name="Rice, sambar and thoran", uses=["rice", "cabbage", "coconut"], minutes=45),
    dinner=Meal(name="Chapati and egg roast", uses=["wheat flour", "egg", "onion"], minutes=35),
)


@app.post("/plan", response_model=MealPlan)
def plan(req: MealPlanRequest):
    days = [MOCK_DAY.model_copy(update={"day": d}) for d in range(1, req.days + 1)]
    return MealPlan(days=days, shopping_list=["curry leaves", "mustard seeds"])
