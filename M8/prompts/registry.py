"""A prompt registry (M8.09): prompts live outside the code, with numbered versions, labels and a change log.

    versions  v1, v2, v3 ... never edited after they're saved (like a Git commit)
    labels    'production' and 'staging' point at a version. Moving a label changes what the app uses,
              with no deploy; moving it back is a rollback (M8.17).
    change log every create and every label move: who, when, why.

The method names follow Langfuse's prompt management (create_prompt, get_prompt(label=...), compile), so moving
to Langfuse later (D6) changes the import, not the app. Files are JSON in prompts/store/ (commit them to Git).
"""
import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_DIR = Path(__file__).resolve().parent / "store"


@dataclass
class Prompt:
    name: str
    version: int
    text: str
    config: dict = field(default_factory=dict)
    labels: list = field(default_factory=list)

    def compile(self, **variables):
        """Fill {{variables}} (Langfuse uses the same double braces). A missing variable is an error, not a blank."""
        missing = set(re.findall(r"{{\s*(\w+)\s*}}", self.text)) - set(variables)
        if missing:
            raise KeyError(f"prompt {self.name} v{self.version} needs {sorted(missing)}")
        return re.sub(r"{{\s*(\w+)\s*}}", lambda m: str(variables[m.group(1)]), self.text)


class Registry:
    def __init__(self, root=None, cache_ttl=30, clock=time.time):
        self.root = Path(root) if root else DEFAULT_DIR
        self.cache_ttl, self.clock, self._cache = cache_ttl, clock, {}

    def _dir(self, name):
        return self.root / name

    def _labels(self, name):
        f = self._dir(name) / "labels.json"
        return json.loads(f.read_text()) if f.exists() else {}

    def _log(self, name, entry):
        with open(self._dir(name) / "changelog.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M", time.localtime(self.clock())), **entry}) + "\n")

    def versions(self, name):
        return sorted(int(p.stem[1:]) for p in self._dir(name).glob("v*.json"))

    def create_prompt(self, name, text, note, author, config=None, labels=()):
        self._dir(name).mkdir(parents=True, exist_ok=True)
        version = (self.versions(name) or [0])[-1] + 1
        (self._dir(name) / f"v{version}.json").write_text(json.dumps(
            {"version": version, "text": text, "config": config or {}, "note": note, "author": author}, indent=1))
        self._log(name, {"event": "create", "version": version, "by": author, "note": note})
        for label in labels:
            self.set_label(name, label, version, author, "created with this label")
        return version

    def set_label(self, name, label, version, by, reason):
        if version not in self.versions(name):
            raise ValueError(f"{name} has no v{version}")
        labels = self._labels(name)
        old = labels.get(label)
        labels[label] = version
        (self._dir(name) / "labels.json").write_text(json.dumps(labels, indent=1))
        self._log(name, {"event": "label", "label": label, "from": old, "to": version, "by": by, "reason": reason})
        self._cache.clear()

    def get_prompt(self, name, label="production", version=None):
        key = (name, label, version)
        hit = self._cache.get(key)
        if hit and hit[1] > self.clock():
            return hit[0]
        if version is None:
            labels = self._labels(name)
            if label not in labels:
                raise KeyError(f"{name} has no '{label}' label")
            version = labels[label]
        data = json.loads((self._dir(name) / f"v{version}.json").read_text())
        p = Prompt(name, version, data["text"], data["config"],
                   [lb for lb, v in self._labels(name).items() if v == version])
        self._cache[key] = (p, self.clock() + self.cache_ttl)
        return p

    get = get_prompt

    def history(self, name):
        f = self._dir(name) / "changelog.jsonl"
        return [json.loads(line) for line in f.read_text().splitlines()] if f.exists() else []
