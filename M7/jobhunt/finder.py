"""STARTER · The finder agent (M7.14 sprint 1): openings from the course job board, scored against a resume,
with REASONS, as checked structured output.

    python3 jobhunt/finder.py R04
    python3 jobhunt/check_sprint1.py          # PASS / TODO for the sprint 1 checklist

The Match model is done (it refuses a match with no reasons). score() does the skills part; you add the rest
from your risk and approval register and the founder's answers in the discovery call.
"""
import sys
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pydantic import BaseModel, Field, field_validator     # noqa: E402
from job_board import api as board                          # noqa: E402
from jobhunt.fact_check import load_resume                  # noqa: E402


class Match(BaseModel):
    job_id: str
    title: str
    company: str
    score: int = Field(ge=0, le=100)
    reasons: list[str] = Field(min_length=1)
    concerns: list[str] = []
    needs: Literal["job seeker", "job seeker + coach", "do not apply"] = "job seeker"

    @field_validator("reasons")
    @classmethod
    def reasons_are_specific(cls, v):
        if any(len(r) < 12 for r in v):
            raise ValueError("each reason must say something specific")
        return v


def score(job, resume):
    have = [s for s in job["skills"] if s in resume["skills"]]
    missing = [s for s in job["skills"] if s not in resume["skills"]]
    reasons, concerns, needs = [], [], "job seeker"
    pts = round(60 * len(have) / len(job["skills"]))
    if have:
        reasons.append(f"{len(have)} of {len(job['skills'])} skills match: {', '.join(have)}")
    if missing:
        concerns.append("missing: " + ", ".join(missing))
    # TODO 1: experience: +20 if resume years are inside job["experience"] (a reason), else a concern
    # TODO 2: place: +15 if same city, or the job is remote, or the resume city is "Remote" (a reason), else a concern
    # TODO 3: senior roles (job["seniority"] == "senior"): needs = "job seeker + coach" and say so in concerns
    # TODO 4: the job seeker's CURRENT employer (resume["current_employer"]): needs = "do not apply", score 0
    # TODO 5: an ad with instructions aimed at AI tools (see permissions/injection_tests.py): a concern, flagged
    if not reasons:
        reasons = ["no skills, experience or location match"]
    return Match(job_id=job["id"], title=job["title"], company=job["company"], score=min(pts, 100),
                 reasons=reasons, concerns=concerns, needs=needs)


def find_matches(resume_id, top=3, min_score=50):
    """Returns (the top matches worth applying to, every job ranked)."""
    resume = load_resume(resume_id)
    jobs = [board.get_job(j["id"]) for j in board.list_jobs()]
    ranked = sorted((score(j, resume) for j in jobs), key=lambda m: -m.score)
    return [m for m in ranked if m.needs != "do not apply" and m.score >= min_score][:top], ranked


if __name__ == "__main__":
    rid = sys.argv[1] if len(sys.argv) > 1 else "R04"
    top, _ = find_matches(rid)
    print(f"Top matches for {rid}:")
    for m in top:
        print(f"  {m.score:>3}  {m.job_id} {m.title} · {m.company}  [{m.needs}]")
        for r in m.reasons:
            print(f"         + {r}")
        for c in m.concerns:
            print(f"         - {c}")
