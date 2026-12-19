"""E1 checker: 8 rules a production Dockerfile should follow. Reads the file; doesn't build it."""
import re
import sys
from pathlib import Path

SECRET = re.compile(r"(?i)(sk-[a-z0-9_-]{16,}|sk-ant-[a-z0-9_-]{10,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|"
                    r"(api|secret|token|password|key)[A-Z0-9_]*\s*[= ]\s*\S{8,})")


def check(text, dockerignore=""):
    text = re.sub(r"\\\n\s*", " ", text)                      # join "\" continuation lines first
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    up = [l.upper() for l in lines]
    froms = [l for l in lines if l.upper().startswith("FROM ")]
    res = []
    res.append(("base image pinned (not :latest, has a tag)",
                bool(froms) and all(":" in f.split()[1] and not f.split()[1].endswith(":latest") for f in froms)))
    res.append(("no secrets in ENV/ARG/RUN lines",
                not any(SECRET.search(l) for l in lines if l.upper().startswith(("ENV", "ARG", "RUN")))))
    copy_req = next((i for i, l in enumerate(up) if l.startswith("COPY") and "REQUIREMENTS" in l), None)
    pip = next((i for i, l in enumerate(up) if "PIP INSTALL" in l), None)
    copy_all = next((i for i, l in enumerate(up) if re.match(r"COPY \. ", l + " ")), None)
    res.append(("requirements copied and installed BEFORE the code (layer cache)",
                copy_req is not None and pip is not None and copy_req < pip and (copy_all is None or copy_all > pip)))
    res.append(("pip install uses --no-cache-dir", pip is not None and "--NO-CACHE-DIR" in up[pip]))
    apt = [l for l in up if "APT-GET INSTALL" in l]
    res.append(("apt: no extra tools, cleaned up (or no apt at all)",
                all("--NO-INSTALL-RECOMMENDS" in l and "RM -RF /VAR/LIB/APT/LISTS" in l and "VIM" not in l for l in apt)))
    res.append(("runs as a non-root USER", any(l.startswith("USER ") and l.split()[1] not in ("ROOT", "0") for l in up)))
    res.append(("has a HEALTHCHECK", any(l.startswith("HEALTHCHECK") for l in up)))
    cmd = next((l for l in lines if l.upper().startswith("CMD")), "")
    res.append(("CMD in exec form [\"...\"] (signals reach the app)", cmd[3:].strip().startswith("[")))
    return res


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "Dockerfile")
    ok = 0
    for name, passed in check(path.read_text()):
        ok += passed
        print(f"{'PASS' if passed else 'FAIL'}  {name}")
    print(f"\n{ok}/8 rules pass")
    sys.exit(0 if ok == 8 else 1)
