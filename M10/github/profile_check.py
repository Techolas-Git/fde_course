"""Check what an interviewer sees on your GitHub (M10.01).

    python3 github/profile_check.py                         # the two course-made profile snapshots
    python3 github/profile_check.py --repo ~/ai-engineer/M8  # one of your local repos

A snapshot (samples/*.json) lists the profile README and the pinned repos with their files and README text, so this
runs offline. For your own repos, point --repo at each pinned project folder before you push."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
SECRET_FILES = re.compile(r"(^|/)(\.env|.*\.pem|id_rsa|credentials\.json|secrets?\.(json|ya?ml|toml))$")
SECRET_TEXT = re.compile(r"(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,})")


def repo_problems(name, files, readme, description=""):
    p = []
    low = readme.lower()
    if not readme.strip():
        return [f"{name}: no README (an interviewer leaves in 10 seconds)"]
    if not description:
        p.append(f"{name}: no one-line description")
    if not re.search(r"https?://(?!github\.com)", readme):
        p.append(f"{name}: no live link in the README")
    if not re.search(r"^#+\s*evals?\b", readme, re.I | re.M):
        p.append(f"{name}: no 'Evals' section (what you measured and the result)")
    if "video" not in low:
        p.append(f"{name}: no 2-minute video link")
    if not any(f.lower().startswith("license") for f in files):
        p.append(f"{name}: no licence file")
    for f in files:
        if SECRET_FILES.search(f):
            p.append(f"{name}: '{f}' is committed: remove it and ROTATE the key (it stays in history)")
    if SECRET_TEXT.search(readme):
        p.append(f"{name}: something that looks like a key is in the README: rotate it")
    if re.search(r"\b(client|partner)\b", readme, re.I) and not re.search(r"course-made|practice case", readme, re.I):
        p.append(f"{name}: names a client or partner: say it was a course-made case")
    return p


def profile_problems(snap):
    p = []
    if not snap.get("profile_readme", "").strip():
        p.append("profile: no profile README (who you are, what you build, links)")
    pinned = snap.get("pinned", [])
    if len(pinned) < 3:
        p.append(f"profile: {len(pinned)} pinned repos (pin your 3-6 best)")
    for r in pinned:
        p += repo_problems(r["name"], r.get("files", []), r.get("readme", ""), r.get("description", ""))
    return p


def local_repo(path):
    path = Path(path).expanduser()
    files = [str(f.relative_to(path)) for f in path.rglob("*") if f.is_file() and ".git/" not in str(f) and "node_modules" not in str(f)]
    readme = (path / "README.md").read_text() if (path / "README.md").exists() else ""
    return repo_problems(path.name, files, readme, description="(set on GitHub)")


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--repo":
        probs = local_repo(sys.argv[2])
        print(f"{sys.argv[2]}: {'looks ready' if not probs else f'{len(probs)} problem(s)'}")
        for x in probs:
            print("  -", x)
        return
    for f in sorted((HERE / "samples").glob("*.json")):
        probs = profile_problems(json.loads(f.read_text()))
        print(f"{f.stem}: {'looks ready' if not probs else f'{len(probs)} problem(s)'}")
        for x in probs:
            print("  -", x)


if __name__ == "__main__":
    main()
