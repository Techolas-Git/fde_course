"""Check a case study before anyone reads it (M10.02).

    python3 portfolio/case_check.py                  # the sample case studies
    python3 portfolio/case_check.py cases/my_case.md

A case study is a customer story with six parts (templates/CASE_STUDY.md). The check looks for the parts, a number
in the outcome, a link for the evidence, and the 'course-made' label when a client or partner is named. Whether the
story is clear is for a reader: try the 90-second test with a friend."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
PARTS = ["The customer and the problem", "Constraints", "What I did and why", "Outcome", "My part", "What I'd do next"]


def sections(md):
    out, cur = {}, None
    for line in md.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            cur = m.group(1).strip().lower()
            out[cur] = ""
        elif cur:
            out[cur] += line + "\n"
    return out


def missing_parts(md):
    have = sections(md)
    return [p for p in PARTS if not any(h.startswith(p.lower()[:12]) for h in have)]


def problems(md):
    p = [f"missing part: {x}" for x in missing_parts(md)]
    s = sections(md)
    outcome = next((v for k, v in s.items() if k.startswith("outcome")), "")
    if outcome and not re.search(r"\d", outcome):
        p.append("the outcome has no number (what changed, by how much?)")
    if "http" not in md:
        p.append("no link to evidence (repo, live app, video or document)")
    if re.search(r"\b(client|partner)\b", md, re.I) and not re.search(r"course-made|practice case", md, re.I):
        p.append("a client or partner is named: say it was a course-made case")
    words = len(re.findall(r"\w+", md))
    if words > 450:
        p.append(f"{words} words: too long to read in 90 seconds (aim for 250-400)")
    if re.search(r"\b(LangGraph|LangChain|MCP|FastAPI|Docker|Kubernetes)\b", next((v for k, v in s.items() if k.startswith("the customer")), "")):
        p.append("tool names in the problem section: start from the customer, not the stack")
    return p


def main():
    files = [Path(a) for a in sys.argv[1:]] or sorted((HERE / "samples").glob("*.md")) + sorted((HERE / "cases").glob("*.md"))
    for f in files:
        pr = problems(f.read_text())
        print(f"{f.parent.name}/{f.name}: {'ready to publish' if not pr else f'{len(pr)} problem(s)'}")
        for x in pr:
            print("  -", x)


if __name__ == "__main__":
    main()
