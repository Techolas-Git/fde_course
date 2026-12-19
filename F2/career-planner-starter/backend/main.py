# AI Career Planner backend · STARTER. Build the rest with Claude Code from SPEC.md.
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from models import CareerPlan, CareerRequest

app = FastAPI(title="AI Career Planner")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])


@app.post("/career-plan", response_model=CareerPlan)
def career_plan(req: CareerRequest):
    # TODO (F2.09): call the LLM via a separate llm.py, validate with CareerPlan, retry once, 502 on failure
    raise NotImplementedError
