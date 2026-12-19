# M10 Job-ready: course files

Unzip into `~/ai-engineer/M10`, then `bash run_all.sh`. Everything runs offline with Python 3.10+ (standard library; pytest for the tests). Every person and company in the samples is made up.

| Folder | What | Units |
|---|---|---|
| `resume/` | `resume_check.py` + four sample resumes (fresher and professional, weak and good) | M10.01 |
| `github/` | `profile_check.py` (profile snapshots, or `--repo PATH` for your own project folder) | M10.01 |
| `portfolio/` | `case_check.py`, `build.py` (markdown case studies -> a static site), three sample case studies and a weak one | M10.02 |
| `takehome/` | two 48-hour take-home briefs (A: invoices, B: booking enquiries) with synthetic data and starter repos | M10.03-M10.04 |
| `debugging/` | two practice repos, each with one planted bug and a complaint (delivery_slots, refund_rules) | M10.07-M10.08 |
| `templates/` | resume (fresher, professional), LinkedIn About, project README, case study, portfolio page, STAR stories, job-search tracker (.xlsx) | M10.01-M10.10 |
| `exercises/` | E1-E9 (code parts) | M10.01-M10.10 |
| `tests/` | `python3 -m pytest -q tests` | |

## Your own files
```
python3 resume/resume_check.py path/to/my_resume.md
python3 github/profile_check.py --repo ~/ai-engineer/M9/my-capstone
python3 portfolio/case_check.py portfolio/cases/my_case.md
python3 portfolio/build.py --name "Your Name" --headline "..." --links "GitHub=https://...,Resume=https://..."
```
The checkers catch mechanical problems only. Whether a line is true, and whether the story is clear, is for a person: get it reviewed.

**Honesty rules:** no invented experience or titles; course-made projects and partner cases labelled as such; the same facts on your resume, LinkedIn and portfolio; no personal data (date of birth, ID numbers, parents' names) on a resume.
