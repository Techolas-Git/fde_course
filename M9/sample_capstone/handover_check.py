"""Check a handover doc before the partner signs it (M9.13).

    python3 sample_capstone/handover_check.py                 # checks the excellent and weak samples
    python3 sample_capstone/handover_check.py docs/HANDOVER.md  # checks your own file
A handover fails if a section is missing, a secret is written in it, or an access item is not ticked."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
SECTIONS = ["what was built", "how to run", "how to update", "costs", "support", "known limits", "access transferred"]
SECRET = re.compile(r"(sk-[A-Za-z0-9_-]{16,}|api[_ ]?key\s*(is|=|:)\s*\S+|key is in \S+\.py|password\s*[:=])", re.I)


def problems(md):
    low = md.lower()
    heads = [h.lower() for h in re.findall(r"^#+\s*(.+)$", md, re.M)]
    out = [f"missing section: {s}" for s in SECTIONS if not any(s in h for h in heads)]
    out += [f"secret or secret location written down: '{m.group(0)}'" for m in SECRET.finditer(md)]
    out += [f"access not transferred: {line.strip()[6:]}" for line in md.splitlines() if line.strip().startswith("- [ ]")]
    if "access transferred" in " ".join(heads) and "rotat" not in low:
        out.append("no key rotation after handover")
    return out


def main():
    for v in sys.argv[1:] or ["excellent", "weak"]:
        path = Path(v) if Path(v).is_file() else HERE / "docs" / v / "HANDOVER.md"
        p = problems(path.read_text())
        print(f"{v}: {'READY TO SIGN' if not p else f'{len(p)} problem(s)'}")
        for x in p:
            print("  -", x)


if __name__ == "__main__":
    main()
