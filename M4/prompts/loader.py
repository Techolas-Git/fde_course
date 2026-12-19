"""Prompts live in files, not in Python strings.

Each prompt is a folder: prompts/<name>/v1.md, v2.md, ... plus a CHANGELOG.md.
A file starts with a small header between --- lines, then the prompt text.
Placeholders look like {{name}}. render() refuses to run if one is missing or unknown,
so a typo can't silently send "{{facts}}" to the model.

    from prompts.loader import load_prompt
    p = load_prompt("support_system", "v3")      # or "latest"
    system = p.render(store_name="Nila Kart", facts=FACTS)
"""
import os
import re
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
PLACEHOLDER = re.compile(r"\{\{\s*(\w+)\s*\}\}")


class PromptError(Exception):
    pass


@dataclass
class Prompt:
    name: str
    version: str
    meta: dict
    body: str
    placeholders: list = field(default_factory=list)

    def render(self, **values) -> str:
        missing = [p for p in self.placeholders if p not in values]
        extra = [k for k in values if k not in self.placeholders]
        if missing or extra:
            raise PromptError(f"{self.name} {self.version}: missing {missing}, unknown {extra}")
        return PLACEHOLDER.sub(lambda m: str(values[m.group(1)]), self.body)


def versions(name):
    folder = os.path.join(HERE, name)
    vs = [f[:-3] for f in os.listdir(folder) if re.fullmatch(r"v\d+\.md", f)]
    return sorted(vs, key=lambda v: int(v[1:]))


def load_prompt(name, version="latest") -> Prompt:
    if version == "latest":
        version = versions(name)[-1]
    path = os.path.join(HERE, name, f"{version}.md")
    if not os.path.exists(path):
        raise PromptError(f"No prompt file {path}")
    text = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise PromptError(f"{path} must start with a --- header ---")
    meta = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    body = text[m.end():].strip("\n")
    names = list(dict.fromkeys(PLACEHOLDER.findall(body)))
    return Prompt(name, version, meta, body, names)
