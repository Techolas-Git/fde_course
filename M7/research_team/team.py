"""The instructor demo: a research assistant TEAM (shown finished in M7.01; built step by step in M7.05–M7.11).

    python3 research_team/team.py "Should a Kochi family go for rooftop solar and an electric scooter?"

  planner    splits the question into sub-questions
  researcher answers each sub-question (search -> read -> cited answer; the M7.02 graph)
  writer     joins the findings into one brief, renumbering the citations
  critic     checks every citation points to a page that was read and every number is in a source;
             sends it back to the writer at most 2 times
Course stand-in rules make the decisions here; in M7.05 the same team runs as a LangGraph supervisor graph,
in M7.07 search moves into an MCP server, in M7.08 the brief waits for a human approval before it is published.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from graphs.researcher_graph import build          # noqa: E402
from agentkit.search import read_page              # noqa: E402


def planner(question):
    q = re.sub(r"(?i)^(should|is|are|do|does|can|what|how)\s+", "", question.rstrip("?"))
    q = re.sub(r"(?i)^an?\s+\w+\s+family\s+(go for|get|buy)\s+", "", q)
    parts = [p.strip() for p in re.split(r"(?i)\s+and\s+(?:an?\s+)?|,\s*", q) if p.strip()]
    subs = []
    for p in parts:
        subs.append(f"{p}: cost and savings")
        subs.append(f"{p}: when is it not worth it, and what goes wrong?")
    return subs[:4]


def researcher(sub):
    state = build().invoke({"question": sub})
    return state["answer"]


def writer(question, findings):
    """Merge answers, renumbering [n] so each source has one number in the whole brief."""
    sources, lines, used = [], [], set()
    for sub, ans in findings:
        body, _, src = ans.partition("\nSources:\n")
        local = re.findall(r"^\[(\d+)\] (.*)$", src, re.M)
        remap = {}
        for n, s in local:
            if s not in sources:
                sources.append(s)
            remap[n] = str(sources.index(s) + 1)
        body = re.sub(r"\[(\d+)\]", lambda m: f"[{remap.get(m.group(1), m.group(1))}]", body)
        chunks = []
        for c in re.findall(r"([^\[]+)(\[\d+\])", body):
            sents = [x for x in re.split(r"(?<=[.!?])\s+", c[0].strip()) if x and x not in used]
            used.update(sents)
            if sents:
                chunks.append(" ".join(sents) + " " + c[1])
        if chunks:
            lines.append(f"- **{sub}** " + " ".join(chunks))
    return (f"# Research brief\n**Question:** {question}\n\n## Findings\n" + "\n".join(lines) +
            "\n\n## Sources\n" + "\n".join(f"[{i}] {s}" for i, s in enumerate(sources, 1)))


def critic(brief):
    """Every [n] must exist in the source list; every number must appear in a cited page."""
    srcs = re.findall(r"^\[(\d+)\] .*?\((https://[^,]+)", brief, re.M)
    ids = {n for n, _ in srcs}
    urls = [u for _, u in srcs]
    from agentkit.search import pages
    text = " ".join(p["text"] for p in pages() if p["url"] in urls)
    problems = [f"[{n}] has no source" for n in re.findall(r"\[(\d+)\]", brief.split("## Sources")[0]) if n not in ids]
    for num in re.findall(r"\d[\d,.]*", brief.split("## Findings")[1].split("## Sources")[0]):
        num = num.strip(".,")
        if num not in text and not re.fullmatch(r"\d", num):
            problems.append(f"number {num} not in a cited page")
    return sorted(set(problems))


def run(question, rounds=2):
    subs = planner(question)
    print("PLANNER   ->", *[f"\n  {i}. {s}" for i, s in enumerate(subs, 1)])
    findings = []
    for s in subs:
        ans = researcher(s)
        n = len(re.findall(r"^\[\d+\]", ans, re.M))
        print(f"RESEARCHER -> {s[:60]:<60} {n} source(s) read")
        findings.append((s, ans))
    for r in range(1, rounds + 1):
        brief = writer(question, findings)
        problems = critic(brief)
        print(f"CRITIC (round {r}) ->", "approved" if not problems else "; ".join(problems))
        if not problems:
            break
        findings = [(s, a) for s, a in findings if not any(p in a for p in problems)]
    return brief


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "Should a Kochi family go for rooftop solar and an electric scooter?"
    print("\n" + run(q))
