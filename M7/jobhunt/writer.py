"""STARTER · The writer agent (M7.14): a cover letter built ONLY from resume facts, then fact-checked.

    python3 jobhunt/writer.py R04 J005

Rules from the founder: letters never invent experience; a career break is stated, not hidden.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from job_board import api as board                       # noqa: E402
from jobhunt.fact_check import fact_check, load_resume   # noqa: E402


def draft_letter(resume, job):
    """TODO 6: return a short letter (about 120 words) that uses ONLY:
      - the job's title, company and city
      - lines from resume["experience"] (turn "Built a ..." into "I built a ...")
      - the job's skills that ARE in resume["skills"]
      - at most one skill the resume lacks, phrased as "I am keen to learn X on the job"
    Start with "Dear hiring team," and end with the person's name. No numbers that aren't in the resume.
    (With a real model: give it ONLY the resume and the job, and still run fact_check.)"""
    raise NotImplementedError


def write(resume_id, job_id):
    """Returns (letter, problems). A letter with problems never goes to the approval queue."""
    resume, job = load_resume(resume_id), board.get_job(job_id)
    letter = draft_letter(resume, job)
    return letter, fact_check(letter, resume, job)


if __name__ == "__main__":
    rid, jid = (sys.argv[1:3] if len(sys.argv) > 2 else ("R04", "J005"))
    letter, problems = write(rid, jid)
    print(letter)
    print("\nfact check:", problems or "every fact is from the resume")
