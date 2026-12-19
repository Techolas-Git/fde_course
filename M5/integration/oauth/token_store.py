"""Keep OAuth tokens out of Git: a local file readable only by you (chmod 600), listed in .gitignore.
In production use a secrets manager or n8n's encrypted credentials instead."""
import json, os, pathlib, time

PATH = pathlib.Path(os.environ.get("TOKEN_FILE", pathlib.Path(__file__).resolve().parents[1] / ".tokens.json"))


def save(data):
    if data.get("expires_in"):
        data["expires_at"] = int(time.time()) + int(data["expires_in"])
    PATH.write_text(json.dumps(data, indent=2))
    os.chmod(PATH, 0o600)


def load():
    return json.loads(PATH.read_text()) if PATH.exists() else {}
