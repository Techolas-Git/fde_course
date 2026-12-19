"""What the AI Career Planner sends to the LLM and what it must get back (checked with Pydantic)."""
from pydantic import BaseModel, Field


class Profile(BaseModel):
    name: str
    education: str
    skills: list[str]
    interests: list[str]
    goal: str


class RoadmapStep(BaseModel):
    days: str = Field(description='e.g. "1-30"')
    focus: str


class CareerPlan(BaseModel):
    target_roles: list[str] = Field(min_length=1)
    skill_gaps: list[str] = Field(min_length=1)
    roadmap: list[RoadmapStep] = Field(min_length=1)
