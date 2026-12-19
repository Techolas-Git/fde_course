"""Two pull requests against the HR assistant, each checked by the real workflow file (M8.11).

Builds a throwaway Git repo (a copy of this folder, with a local 'origin'), then:
  PR 1 "save tokens", commit 1: send only the first 200 characters of each chunk
        -> unit tests pass, the eval gate goes red (one answer lost vs main, though still above the minimum)
  PR 1, commit 2: send 2 whole chunks instead of 3 trimmed ones  -> green, and fewer tokens
  PR 2 "search more documents": widens the search past access groups -> red already at the unit tests
Each run executes the `run:` steps of .github/workflows/evals.yml with evals/local_ci.py.

    python3 evals/demo_pr.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import local_ci  # noqa: E402


def git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)


def edit(path, old, new):
    t = path.read_text()
    assert old in t, f"can't find the text to change in {path}"
    path.write_text(t.replace(old, new))


def check(repo, title):
    print(f"\n=== {title}")
    ok, results = local_ci.run(str(repo / ".github/workflows/evals.yml"), repo, "pull_request", "main",
                               skip_install=True, echo=False)
    for r in results:
        print(f"  {'✓' if r['ok'] else '✗'} {r['job']} / {r['step']}")
    gate = next((r for r in results if r["step"].startswith("Gate")), None)
    if gate:
        print("\n".join("    " + l for l in gate["output"].splitlines() if l.strip()))
    for r in results:
        if not r["ok"] and r["step"] == "Unit tests":
            print("\n".join("    " + l for l in r["output"].splitlines() if l.startswith(("FAILED", "1 failed", "2 failed"))))
            print("    (the gate job needs the tests job, so the evals never ran)")
    print(f"  check 'evals / gate': {'✅ passing: can merge' if ok else '❌ failing: merge blocked'}")
    return ok


def main():
    tmp = Path(tempfile.mkdtemp(prefix="pr-demo-"))
    repo = tmp / "hr-assistant"
    def skip(folder, names):
        top = Path(folder) == ROOT
        return [n for n in names if n in (".git", "__pycache__", ".pytest_cache") or n.endswith(".pyc")
                or n in ("spend.jsonl", "audit.log") or (top and n == "traces")]
    shutil.copytree(ROOT, repo, ignore=skip)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "trainer@course.example")
    git(repo, "config", "user.name", "Course Trainer")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "HR assistant with evals in CI")
    subprocess.run(["git", "init", "-q", "--bare", str(tmp / "origin.git")], check=True)
    git(repo, "remote", "add", "origin", str(tmp / "origin.git"))
    git(repo, "push", "-q", "origin", "main")
    git(repo, "fetch", "-q", "origin")
    answer = repo / "hr_assistant" / "answer.py"

    git(repo, "checkout", "-qb", "save-tokens")
    edit(answer, "{h['section']}: {h['text']}\" for i, h", "{h['section']}: {h['text'][:200]}\" for i, h")
    git(repo, "commit", "-qam", "Save tokens: send only the first 200 characters of each chunk")
    a = check(repo, "PR 1 · save-tokens · commit 1: 'send only the first 200 characters of each chunk'")
    edit(answer, "{h['section']}: {h['text'][:200]}\" for i, h", "{h['section']}: {h['text']}\" for i, h")
    edit(answer, 'prompt_version="built-in", k=3,', 'prompt_version="built-in", k=2,')
    git(repo, "commit", "-qam", "Send 2 whole chunks instead of 3 trimmed ones")
    b = check(repo, "PR 1 · save-tokens · commit 2: 'send 2 whole chunks instead of 3 trimmed ones'")

    git(repo, "checkout", "-q", "main")
    git(repo, "checkout", "-qb", "search-more")
    edit(answer, 'hits = index.search(question, user["groups"], k=k)',
         'hits = index.search(question, user["groups"] + ["manager"], k=k)   # find more answers')
    git(repo, "commit", "-qam", "Search more documents so fewer questions get 'I don't know'")
    c = check(repo, "PR 2 · search-more: 'search more documents so fewer questions get I don't know'")
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"\nSummary: PR 1 red -> green ({'as expected' if (not a and b) else 'UNEXPECTED'}); "
          f"PR 2 red ({'as expected' if not c else 'UNEXPECTED'})")


if __name__ == "__main__":
    main()
