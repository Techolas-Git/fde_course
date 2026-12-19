"""Check your README against template v2 before you open the PR.

Usage:  python tools/readme_check.py README.md
It looks for the required sections, a live link, MAE numbers in rupees, and a demo video link.
It can't judge whether what you wrote is true. Your reviewer and the trainer do that.
"""
import re
import sys

REQUIRED = [  # (heading words to look for, why it matters)
    ("how to run", "a stranger must be able to run it"),
    ("live link", "the dealer can try it without installing anything"),
    ("assumptions", "says what you took for granted"),
    ("limits", "says what the model can't do"),
    ("evals", "the numbers that prove it works"),
    ("data source", "where the data came from"),
    ("licence", "whether you may use the data"),
    ("demo video", "the 2-minute video"),
]


def main(path):
    text = open(path, encoding="utf-8").read()
    low = text.lower()
    headings = [h.lower() for h in re.findall(r"^#+\s*(.+)$", text, re.M)]
    passed = 0
    for words, why in REQUIRED:
        ok = any(words in h for h in headings)
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  section '{words}'" + ("" if ok else f"  ← missing: {why}"))
    checks = [
        ("live link is a real https URL", bool(re.search(r"https://[\w.-]+\.(onrender\.com|vercel\.app|[a-z]{2,})(/\S*)?", text))
         and "your-app" not in low),
        ("Evals give cross-validated MAE", "cross-validated" in low or "cv mae" in low),
        ("Evals give test MAE", "test mae" in low),
        ("MAE is in rupees (₹ / lakh)", bool(re.search(r"₹\s?[\d.,]+\s?(lakh|cr)?", text))),
        ("Evals say where it fails", any(w in low for w in ["fails", "worst", "biggest miss", "struggles"])),
        ("demo video link present", bool(re.search(r"(youtu\.?be|drive\.google\.com|loom\.com)", low))),
        ("no TODO or placeholder left", not any(w in low for w in ["todo", "replace-with", "your-app", "xxx"])),
    ]
    for name, ok in checks:
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    total = len(REQUIRED) + len(checks)
    print(f"\n{passed}/{total} checks passed")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "README.md")
