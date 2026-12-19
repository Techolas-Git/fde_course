"""Tools an agent can use (M7.01), with input checks done in OUR code, not left to the model (M4.11).

A tool = a name, a description the model reads, the inputs it takes, and a Python function.
`writes=True` marks a tool that changes something in the world (send, apply, append): M7.08 puts a human
approval in front of those.
"""
import json
from dataclasses import dataclass, field
from typing import Callable

from . import search as S


@dataclass
class Tool:
    name: str
    description: str
    params: dict                       # {"query": str, "k": int}
    fn: Callable
    writes: bool = False
    required: tuple = field(default=())

    def check(self, args):
        """Return an error message, or "" if the arguments are fine."""
        if not isinstance(args, dict):
            return "arguments must be an object"
        for k in self.required or tuple(self.params):
            if k not in args:
                return f"missing argument {k!r}"
        for k, v in args.items():
            if k not in self.params:
                return f"unknown argument {k!r}"
            if not isinstance(v, self.params[k]):
                return f"{k!r} must be {self.params[k].__name__}"
        return ""

    def run(self, args):
        err = self.check(args)
        if err:
            return {"error": err}
        try:
            return {"result": self.fn(**args)}
        except Exception as e:                          # never swallow it: the model sees the error
            return {"error": f"{type(e).__name__}: {e}"}

    def schema(self):
        """JSON schema, the shape real tool-calling APIs and MCP use."""
        jt = {str: "string", int: "integer", float: "number", bool: "boolean"}
        return {"name": self.name, "description": self.description,
                "input_schema": {"type": "object", "properties": {k: {"type": jt[t]} for k, t in self.params.items()},
                                 "required": list(self.required or self.params)}}


def as_text(x):
    return json.dumps(x, ensure_ascii=False)


SEARCH = Tool("search", "Search the web pages. Returns up to 5 results: id, title, url, snippet. Use short keyword queries.",
              {"query": str}, lambda query: S.search(query, 5))
READ = Tool("read_page", "Read one page in full by its id (from search results). Read before you quote it.",
            {"page_id": str}, lambda page_id: S.read_page(page_id))
RESEARCH_TOOLS = [SEARCH, READ]
