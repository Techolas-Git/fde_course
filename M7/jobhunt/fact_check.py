"""M7.14 · The letter fact checker (given to you, done): a cover letter may only use facts from the resume.

    python3 jobhunt/fact_check.py          # checks a good letter and a letter that "improves" the resume

Like M6.09's citation check, but the source is the resume. It flags:
  * numbers (years, %, counts) that are not in the resume
  * skills or tools the resume doesn't list (from a known-skills list)
  * employers, colleges or titles the resume doesn't mention (capitalised names)
  * claims of seniority ("led a team", "senior", "managed") the resume doesn't support
A flagged letter goes back to the writer once, then to a person: it never goes out as it is.
What it can't catch: a made-up project described in plain words ("I built a payments app"). That is why a
person reads every letter before approving it, and why the writer only copies from the resume's lines.
"""
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
KNOWN_SKILLS = {"python", "sql", "excel", "power bi", "fastapi", "react", "javascript", "node", "docker", "aws", "kubernetes",
                "rag", "llm apis", "langgraph", "pytest", "playwright", "testing", "git", "n8n", "crm", "apis", "tableau",
                "machine learning", "ml", "statistics", "airflow", "etl", "java", "c++", "go", "rust", "leadership",
                "communication", "requirements", "scikit-learn", "pytorch", "linux", "ci/cd"}
SENIOR_CLAIMS = re.compile(r"(?i)\b(led (a|the) team|team lead|managed (a|the)? ?team|senior|head of|mentored)\b")
ALLOWED_NAMES = {"Dear", "I", "My", "In", "At", "Thank", "Thanks", "Regards", "Yours", "Best", "Sincerely", "Hiring",
                 "Team", "The", "This", "With", "As", "Kind", "Warm", "Please", "B.Tech", "Kerala", "India"}


def load_resume(resume_id):
    return json.loads((DATA / "resumes" / f"{resume_id}.json").read_text())


def resume_text(r):
    return " ".join([r["name"], r["city"], r["education"], " ".join(r["skills"]), " ".join(r["experience"]),
                     r["looking_for"], str(r["years_experience"]), r.get("current_employer") or ""])


def fact_check(letter, resume, job=None):
    """Return a list of problems ([] = every fact is from the resume). `job` names (company, title) are allowed."""
    src = resume_text(resume).lower()
    allowed_extra = ""
    if job:
        allowed_extra = " ".join([job["company"], job["title"], job["city"]]).lower()
    problems = []
    body = re.sub(r"(?i)^dear [^\n,]*,?", "", letter.strip())
    numbers_ok = set(re.findall(r"\b\d+(?:\.\d+)?%?", src + " " + allowed_extra))   # whole numbers, not substrings:
    for num in re.findall(r"\b\d+(?:\.\d+)?%?", body):                             # '5' must not match inside '2025'
        if num not in numbers_ok:
            problems.append(f"number {num} is not in the resume")
    for skill in KNOWN_SKILLS:
        if re.search(rf"(?<![a-z]){re.escape(skill)}(?![a-z])", body.lower()) and skill not in src:
            if not (job and skill in [s.lower() for s in job.get("skills", [])] and re.search(
                    rf"(?i)(learn|learning|keen|eager|want to|would like to)[^.]*{re.escape(skill)}", body)):
                problems.append(f"skill '{skill}' is not in the resume")
    if SENIOR_CLAIMS.search(body) and resume["years_experience"] < 5:
        problems.append(f"claims seniority ('{SENIOR_CLAIMS.search(body).group(0)}') with {resume['years_experience']} years' experience")
    for name in re.findall(r"\b([A-Z][a-z]+(?: [A-Z][a-z]+)+)\b", body):
        if name.lower() not in src and name.lower() not in allowed_extra and name.split()[0] not in ALLOWED_NAMES:
            problems.append(f"name '{name}' is not in the resume")
    return sorted(set(problems))


if __name__ == "__main__":
    r = load_resume("R04")
    job = {"company": "Vembanad Fintech", "title": "Junior Forward Deployed Engineer", "city": "Kochi",
           "skills": ["python", "rag", "client communication", "sql"]}
    good = ("Dear hiring team,\nI am applying for the Junior Forward Deployed Engineer role at Vembanad Fintech. "
            "In a course project I built a city travel guide with cited answers and an evaluation report, "
            "using Python, RAG and LLM APIs. I am keen to learn SQL properly on the job. Thank you for reading.")
    bad = ("Dear hiring team,\nWith 3 years of experience as a team lead at Infopark Solutions, I led a team of 6 "
           "and cut support costs by 40% using Python, Docker and Kubernetes.")
    print("Resume R04:", r["years_experience"], "years ·", ", ".join(r["skills"]))
    print("\nGOOD letter ->", fact_check(good, r, job) or "no problems: every fact is from the resume")
    print("\nIMPROVED letter ->")
    for p in fact_check(bad, r, job):
        print("  -", p)
