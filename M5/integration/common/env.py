"""Load settings from a .env file (KEY=value lines) into os.environ. No extra package needed.
Secrets live in .env, which is in .gitignore. Never paste them into code, chats or screenshots."""
import os, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_env(path=None):
    p = pathlib.Path(path) if path else ROOT / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"'))


def need(name):
    """Read a required setting, or stop with a clear message."""
    v = os.environ.get(name)
    if not v:
        raise SystemExit(f"Missing {name}. Add it to M5/integration/.env (see .env.example).")
    return v


def mask(secret, keep=4):
    """Show a secret safely in logs: 'xoxb-demo-1a2b3c' -> 'xoxb…3c (16 chars)'."""
    if not secret:
        return "(none)"
    return f"{secret[:keep]}…{secret[-2:]} ({len(secret)} chars)"
