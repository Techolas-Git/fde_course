from typing import Literal

from pydantic import BaseModel, Field


class CareerRequest(BaseModel):
    education: str = Field(min_length=2, max_length=200)
    skills: list[str] = Field(min_length=1, max_length=20)
    interests: list[str] = Field(default=[], max_length=10)
    goal: str = Field(min_length=5, max_length=300)


class Role(BaseModel):
    title: str
    why_it_fits: str


class SkillGap(BaseModel):
    skill: str
    priority: Literal["high", "medium", "low"]


class RoadmapBlock(BaseModel):
    weeks: str
    focus: str
    tasks: list[str] = Field(min_length=1)


class CareerPlan(BaseModel):
    target_roles: list[Role] = Field(min_length=2, max_length=4)
    skill_gaps: list[SkillGap]
    roadmap: list[RoadmapBlock] = Field(min_length=3, max_length=6)
    disclaimer: str
