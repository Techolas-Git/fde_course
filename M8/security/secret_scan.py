"""Find secrets before they leak (M8.06): in files AND in Git history. Deleting a key in a later commit does NOT
remove it: it stays in history, so a committed key must be ROTATED (made useless), not just deleted.

    python3 security/secret_scan.py PATH            # files only
    python3 security/secret_scan.py PATH --history  # every commit too (needs git)
Course scanner: about 10 patterns, easy to read. In real projects run gitleaks or trufflehog, and GitHub's
push protection, as well; they know hundreds of formats.
"""
import math
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    "OpenAI key": r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}",
    "Anthropic key": r"sk-ant-[A-Za-z0-9_-]{20,}",
    "AWS access key id": r"AKIA[0-9A-Z]{16}",
    "GitHub token": r"gh[pousr]_[A-Za-z0-9]{30,}",
    "Google API key": r"AIza[0-9A-Za-z_-]{35}",
    "Private key": r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    "Azure storage connection string": r"DefaultEndpointsProtocol=https;AccountName=[^;]+;AccountKey=[A-Za-z0-9+/=]{40,}",
    "Password in a URL": r"[a-z]+://[^/\s:@]+:[^/\s@]{6,}@",
    "Slack webhook": r"https://hooks\.slack\.com/services/[A-Za-z0-9/]{20,}",
}
# NAME = "value" in code, or NAME=value at the start of a line (.env style). Code like key = rsa.generate() is not a secret.
ASSIGN = re.compile(r"(?i)(?:\b([A-Z0-9_]*(?:KEY|SECRET|TOKEN|PASSWORD|PEPPER))\s*[:=]\s*['\"]([^\s'\"]{12,})['\"]"
                    r"|^\s*(?:export\s+)?([A-Z0-9_]*(?:KEY|SECRET|TOKEN|PASSWORD|PEPPER))=([^\s'\"#]{12,}))")
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}
ALLOW = ("course-", "change-me", "example", "not-a-real", "xxxx", "$", "<", "secretref:")


def entropy(s):
    return -sum(s.count(c) / len(s) * math.log2(s.count(c) / len(s)) for c in set(s))


def scan_text(text, where):
    found = []
    for i, line in enumerate(text.splitlines(), 1):
        for name, pat in PATTERNS.items():
            for m in re.finditer(pat, line):
                if not any(a in m.group(0).lower() for a in ALLOW):
                    found.append((where, i, name, m.group(0)[:8] + "…"))
        for m in ASSIGN.finditer(line):
            name, val = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            if not any(a in val.lower() for a in ALLOW) and entropy(val) > 3.5:
                found.append((where, i, f"high-entropy value for {name}", val[:4] + "…"))
    return found


def ignored(root):
    """.secretscanignore: one path prefix per line (e.g. the E1 exercise, which contains a FAKE key on purpose)."""
    f = Path(root) / ".secretscanignore"
    return [l.strip() for l in f.read_text().splitlines() if l.strip() and not l.startswith("#")] if f.exists() else []


def scan_files(root):
    out, skip = [], ignored(root)
    for p in Path(root).rglob("*"):
        rel = str(p.relative_to(root))
        if any(rel.startswith(s) for s in skip):
            continue
        if p.is_file() and not (set(p.parts) & SKIP_DIRS) and p.stat().st_size < 1_000_000:
            try:
                out += scan_text(p.read_text(), str(p.relative_to(root)))
            except UnicodeDecodeError:
                pass
    return out


def scan_history(root):
    log = subprocess.run(["git", "-C", str(root), "log", "-p", "--all", "--format=commit %h %s"],
                         capture_output=True, text=True).stdout
    out, commit = [], None
    for line in log.splitlines():
        if line.startswith("commit "):
            commit = line[7:]
        elif line.startswith("+") and not line.startswith("+++"):
            out += [(f"history {commit}", 0, n, v) for _, _, n, v in scan_text(line[1:], "")]
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    hits = scan_files(root) + (scan_history(root) if "--history" in sys.argv else [])
    for where, line, name, shown in hits:
        print(f"{where}:{line}  {name}  {shown}")
    print(f"\n{len(hits)} possible secret(s)" + ("" if hits else ": clean"))
    sys.exit(1 if hits else 0)
