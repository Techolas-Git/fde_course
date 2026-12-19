"""Code-freeze check: run this before you submit your PR at the end of F3.28 (the code freeze).

Usage:  python tools/freeze_check.py  [project-folder]
Checks the 'done means' files exist, raw data is untouched, tests pass, and git has nothing uncommitted.
"""
import hashlib
import subprocess
import sys
from pathlib import Path

NEEDED = {  # path pattern: what it is (from the 'done means' checklist)
    "README.md": "README (template v2)",
    "docs/FINDINGS_MEMO.md": "findings memo, final",
    "docs/AI_USE_LOG.md": "AI use log",
    "docs/DATA_DICTIONARY.md": "data dictionary",
    "docs/CLEANING_LOG.md": "cleaning log",
    "model/*.joblib": "saved model",
    "tests/test_*.py": "tests",
    "data/raw/*": "raw data (untouched)",
}


def main(folder):
    root = Path(folder).resolve()
    ok_all = True
    for pattern, what in NEEDED.items():
        found = sorted(root.glob(pattern))
        ok = bool(found)
        ok_all &= ok
        print(f"{'PASS' if ok else 'FAIL'}  {what:<28} {', '.join(str(f.relative_to(root)) for f in found[:2]) or 'not found: ' + pattern}")

    sums = root / "data" / "raw" / "CHECKSUMS.txt"
    if sums.exists():
        bad = []
        for line in sums.read_text().split("\n"):
            if line.strip():
                digest, name = line.split(maxsplit=1)
                if hashlib.sha256((root / "data" / "raw" / name).read_bytes()).hexdigest() != digest:
                    bad.append(name)
        ok = not bad
        print(f"{'PASS' if ok else 'FAIL'}  raw files match CHECKSUMS.txt {'' if ok else bad}")
    else:
        ok = False
        print("FAIL  raw/CHECKSUMS.txt missing: create it once with  sha256sum data/raw/* > data/raw/CHECKSUMS.txt  (then edit paths to bare names)")
    ok_all &= ok

    t = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=root, capture_output=True, text=True)
    last = (t.stdout.strip().split("\n") or [""])[-1]
    ok = t.returncode == 0
    ok_all &= ok
    print(f"{'PASS' if ok else 'FAIL'}  tests: {last}")

    g = subprocess.run(["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True)
    if g.returncode != 0:
        print("SKIP  git status: not a git repository here")
    else:
        ok = g.stdout.strip() == ""
        ok_all &= ok
        print(f"{'PASS' if ok else 'FAIL'}  git: {'everything committed' if ok else str(len(g.stdout.strip().splitlines())) + ' file(s) not committed'}")

    print("\nREADY FOR CODE FREEZE: open or update your PR now" if ok_all else "\nNOT READY: fix every FAIL, then run this again")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
