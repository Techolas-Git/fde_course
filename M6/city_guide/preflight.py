"""Pre-flight check before code freeze and demo day (M6.20). Run it on your project folder:

  python3 city_guide/preflight.py data/deliverables/ship_sample          # the sample that passes
  python3 city_guide/preflight.py .                                      # your own project
  LIVE_URL=https://your-app.example.in python3 city_guide/preflight.py . # also wake and check the live link

It checks what is checkable: the README v2 (Evals table with numbers, links to the report, design doc, handover doc,
demo video, live link), the AI use log, no secrets in the files, .env ignored, spending cap + rate limit in
.env.example, and the docs present. It can't judge your demo: rehearse it.
"""
import os, re, sys, urllib.request

KEY = re.compile(r"(sk-[A-Za-z0-9]{20,}|sk-ant-[A-Za-z0-9-]{20,}|AIza[0-9A-Za-z_-]{30,}|ghp_[A-Za-z0-9]{30,})")


def read(p):
    try:
        return open(p, encoding="utf-8", errors="ignore").read()
    except OSError:
        return ""


def checks(root):
    readme = read(os.path.join(root, "README.md"))
    evals = readme.split("## Evals", 1)[1].split("\n## ", 1)[0] if "## Evals" in readme else ""
    env_ex = read(os.path.join(root, ".env.example"))
    ignore = read(os.path.join(root, ".gitignore"))
    files = [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs
             if ".git" not in d and not f.endswith((".pkl", ".png", ".gif", ".mp4", ".pdf"))]
    leaked = [os.path.relpath(f, root) for f in files if KEY.search(read(f)) and not f.endswith(".env")]
    return [
        ("README: an Evals section with a results table", "|" in evals and bool(re.search(r"\d+%|\d+ of \d+", evals))),
        ("README: links to the evaluation report, design doc and handover doc",
         all(re.search(p, readme, re.I) for p in ["eval", "design", "handover"]) and readme.count("](") >= 3),
        ("README: live link and 2-minute demo video", bool(re.search(r"(?i)live link", readme)) and bool(re.search(r"(?i)video", readme))),
        ("README: known limits, in plain words", bool(re.search(r"(?i)## limits|known limits", readme))),
        ("AI_USE_LOG.md with what you checked", os.path.exists(os.path.join(root, "AI_USE_LOG.md")) and
         read(os.path.join(root, "AI_USE_LOG.md")).count("|") >= 8),
        ("No API keys in the files", not leaked),
        (".env is in .gitignore", bool(re.search(r"(?m)^\.env\s*$", ignore))),
        ("Spending cap and rate limit set in .env.example", "SPEND_CAP_RS" in env_ex and "RATE_LIMIT_PER_MIN" in env_ex),
        ("Design doc, handover doc and evaluation report in docs/",
         all(os.path.exists(os.path.join(root, "docs", f)) for f in ["DESIGN_DOC.md", "HANDOVER_DOC.md", "EVAL_REPORT.md"])),
    ], leaked


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    rows, leaked = checks(root)
    for name, ok in rows:
        print(f"  [{'x' if ok else ' '}] {name}")
    if leaked:
        print("  !! possible keys in: " + ", ".join(leaked) + "  -> remove them, rotate the key, rewrite git history")
    url = os.environ.get("LIVE_URL")
    if url:
        try:
            ok = urllib.request.urlopen(url.rstrip("/") + "/health", timeout=30).status == 200
        except Exception as e:                    # a sleeping free tier can take 30-60 s to wake
            ok = False
            print(f"  live link: {e}")
        rows.append(("Live link answers /health", ok))
        print(f"  [{'x' if ok else ' '}] Live link answers /health (a free tier may need waking 10 minutes before the demo)")
    else:
        print("  [?] Live link not checked: set LIVE_URL (and open it 10 minutes before your slot)")
    n = sum(ok for _, ok in rows)
    print(f"\nPre-flight: {n}/{len(rows)}. " + ("Ready for code freeze." if n == len(rows) else "Fix the empty boxes before code freeze."))
