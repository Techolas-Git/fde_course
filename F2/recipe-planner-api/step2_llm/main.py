# Recipe planner · DEMO STEP 2 (F2.09): /plan now calls the LLM
# Run:  uvicorn main:app --reload    (needs ANTHROPIC_API_KEY in .env)
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

import llm                                        # noqa: E402  (after load_dotenv)
from models import MealPlan, MealPlanRequest      # noqa: E402

app = FastAPI(title="AI Recipe Planner")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])


@app.post("/plan", response_model=MealPlan)
def plan(req: MealPlanRequest):
    try:
        return llm.get_plan(req)
    except llm.PlanError as e:
        raise HTTPException(status_code=502, detail=str(e))
