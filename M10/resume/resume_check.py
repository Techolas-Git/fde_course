"""Check a resume written in markdown before a person reviews it (M10.01).

    python3 resume/resume_check.py                     # checks the four course-made samples
    python3 resume/resume_check.py my_resume.md        # checks your file

It catches the mechanical problems (no numbers, vague verbs, buzzwords, a 40-tool skills line, claims with no
link, personal data that shouldn't be there, a client named without saying it was a course case). It can't tell
whether a line is TRUE or whether the story is good: that's the review."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
VAGUE = ["worked on", "responsible for", "helped with", "involved in", "exposure to", "familiar with", "assisted in", "participated in"]
BUZZ = ["passionate", "hardworking", "hard-working", "go-getter", "synergy", "results-driven", "team player", "ninja", "rockstar", "guru", "dynamic", "self-motivated"]
PERSONAL = [("an Aadhaar-like number", r"\b\d{4}\s?\d{4}\s?\d{4}\b"), ("date of birth", r"\b(date of birth|dob)\b"),
            ("father's or mother's name", r"\b(father|mother)'?s name\b"), ("marital status", r"\bmarital status\b"),
            ("religion or caste", r"\b(religion|caste)\b"), ("a photo", r"!\[[^\]]*\]\(")]
MAX_WORDS = 600       # about one page
MAX_SKILLS = 15


def bullets(md):
    out = [l.strip()[2:].strip() for l in md.splitlines() if l.strip().startswith(("- ", "* "))]
    return [b for b in out if not b.lower().startswith(("links:", "link:"))]   # link lines aren't claims


def bullet_problems(line):
    low = line.lower()
    out = [f"vague verb '{v}'" for v in VAGUE if v in low]
    if not re.search(r"\d", line):
        out.append("no number (how many, how fast, how much, what score?)")
    return out


def personal_data(md):
    low = md.lower()
    return [name for name, rx in PERSONAL if re.search(rx, low)]


def check(md):
    probs = []
    words = len(re.findall(r"\w+", md))
    if words > MAX_WORDS:
        probs.append(f"{words} words: over one page (aim for under {MAX_WORDS})")
    for name in personal_data(md):
        probs.append(f"personal data: {name} (remove it; employers don't need it)")
    low = md.lower()
    for b in BUZZ:
        if re.search(rf"\b{re.escape(b)}\b", low):
            probs.append(f"buzzword '{b}': show it with a result instead")
    for line in md.splitlines():
        if line.lower().startswith(("skills:", "**skills:**", "- skills:")) or line.lower().startswith("**skills**"):
            n = len([s for s in re.split(r"[,·|]", line.split(":", 1)[-1]) if s.strip()])
            if n > MAX_SKILLS:
                probs.append(f"skills line lists {n} items: keep the {MAX_SKILLS} you can defend in an interview")
    weak = [(b, p) for b in bullets(md) for p in [bullet_problems(b)] if p]
    for b, p in weak[:6]:
        probs.append(f"'{b[:60]}...': {'; '.join(p)}")
    if len(weak) > 6:
        probs.append(f"... and {len(weak) - 6} more bullets like these")
    proj = md.split("## Projects", 1)[1].split("\n## ", 1)[0] if "## Projects" in md else ""
    for entry in re.findall(r"^### (.+)$", proj, re.M):
        block = proj.split(f"### {entry}", 1)[1].split("\n### ", 1)[0]
        if "http" not in block:
            probs.append(f"project '{entry}': no link to the repo, live app or video")
        if re.search(r"\b(client|partner|customer)\b", block, re.I) and not re.search(r"course-made|course case|practice case", block, re.I):
            probs.append(f"project '{entry}' names a client or partner: say it was a course-made case")
    return probs


def main():
    files = [Path(a) for a in sys.argv[1:]] or sorted((HERE / "samples").glob("*.md"))
    for f in files:
        p = check(f.read_text())
        print(f"{f.name}: {'no mechanical problems (now get it reviewed)' if not p else f'{len(p)} problem(s)'}")
        for x in p:
            print("  -", x)


if __name__ == "__main__":
    main()
