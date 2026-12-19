# Portfolio page: what goes on it

1. Your name and one line (the same as your resume and LinkedIn headline)
2. Links: GitHub, resume (PDF), LinkedIn, email
3. Three case studies (CASE_STUDY.md), capstone first, each a card with: title, the honest label, one outcome sentence
4. Nothing else needed. No skill bars, no photos of code, no "coming soon".

Build it: put your case studies in `portfolio/cases/`, run `python3 portfolio/build.py --name "..." --headline "..." --links "GitHub=...,Resume=..."`, check with `python3 portfolio/case_check.py`, then publish the `site/` folder (for example with GitHub Pages).
