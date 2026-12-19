"""Tool calling, provider-neutral (M4.11).

A TOOL is a function in OUR app that the model may ask us to run. The model never
runs anything itself: it only replies "please call get_order with order_id=NK-10234".
Our code checks that request, runs the function, and sends the result back.

One Tool definition here is turned into each provider's format:
    Claude  -> {"name", "description", "input_schema"}
    OpenAI  -> {"type": "function", "name", "description", "parameters"}   (Responses API)
    Gemini  -> {"function_declarations": [{"name", "description", "parameters"}]}
The three formats hold the same three things: a NAME, a DESCRIPTION the model reads
to decide when to use the tool, and an INPUT SCHEMA (JSON Schema) for the arguments.
"""
import json
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


@dataclass
class Tool:
    name: str                       # snake_case verb_noun: get_order, run_sql
    description: str                # WHEN to use it, WHAT it returns, its limits
    input_schema: Dict[str, Any]    # JSON Schema for the arguments
    fn: Callable[..., Any]          # the Python function that does the work
    read_only: bool = True          # False = changes data -> needs confirmation
    timeout: float = 5.0            # seconds we allow the function

    # ---- the same tool in each provider's format -----------------------------
    def for_claude(self):
        return {"name": self.name, "description": self.description, "input_schema": self.input_schema}

    def for_openai(self):
        return {"type": "function", "name": self.name, "description": self.description,
                "parameters": self.input_schema}

    def for_gemini(self):
        return {"name": self.name, "description": self.description, "parameters": self.input_schema}


@dataclass
class ToolCall:
    id: str                         # the provider's id for this request (we echo it back)
    name: str
    args: Dict[str, Any]


@dataclass
class ToolResult:
    id: str
    name: str
    content: str                    # what the model reads (JSON text)
    is_error: bool = False


# The neutral transcript: a list of these three kinds of item.
@dataclass
class Text:
    role: str                       # "user" or "assistant"
    content: Any                    # str, or a list of parts (text + images) for multimodal


@dataclass
class AskTools:                     # the model's turn: "please run these"
    calls: List[ToolCall]
    text: str = ""


@dataclass
class ToolResults:                  # our turn: "here is what they returned"
    results: List[ToolResult]


@dataclass
class ModelTurn:
    text: str
    calls: List[ToolCall]
    input_tokens: int = 0
    output_tokens: int = 0
    model: str = ""
    provider: str = ""

    @property
    def wants_tools(self):
        return bool(self.calls)


def as_json(x) -> str:
    return json.dumps(x, ensure_ascii=False, default=str)
