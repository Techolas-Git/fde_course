"""Metadata filters (M6.06).

A filter is a small dict, e.g. {"status": "current", "location": "Kochi"}. A chunk passes if, for every key,
its metadata value equals the filter value (or is in the list, if the filter value is a list).
location/department filters also let through chunks that have NO location/department (company-wide docs).

Filter BEFORE the search (only matching chunks are searched) whenever you can. Filtering AFTER a top-k search
can leave you with few or no results: the top 5 may all be old versions.

extract_filters(question) lets an LLM turn a question into filters ("leave rules for the Kochi office this year"
-> {"status": "current", "location": "Kochi"}). Always CHECK what comes back (allowed keys and values only):
a wrong filter silently hides the right answer.
"""
import json, re
from typing import Literal, Optional
from pydantic import BaseModel, ValidationError

ALLOWED = {
    "status": ["current", "superseded"],
    "location": ["Kochi", "Thiruvananthapuram"],
    "department": ["Engineering", "Sales", "HR"],
    "type": ["policy", "faq", "guide", "procedure"],
}
OPEN_KEYS = ("location", "department")       # chunks with no value for these keys still pass


class Filters(BaseModel):
    """The ONLY shape we accept from an LLM. Anything else is rejected."""
    status: Optional[Literal["current", "superseded"]] = None
    location: Optional[Literal["Kochi", "Thiruvananthapuram"]] = None
    department: Optional[Literal["Engineering", "Sales", "HR"]] = None
    type: Optional[Literal["policy", "faq", "guide", "procedure"]] = None

    model_config = {"extra": "forbid"}


def matches(chunk, flt):
    for k, v in (flt or {}).items():
        if v is None:
            continue
        cv = chunk.get(k)
        if k in OPEN_KEYS and cv is None:
            continue
        if isinstance(v, list):
            if cv not in v:
                return False
        elif cv != v:
            return False
    return True


# ---------- the LLM step: question -> filters ----------
FILTER_PROMPT = """Turn the staff question into search filters. Reply with JSON only, using only these keys and values:
status: "current" | "superseded"   (use "current" unless the question asks about an old version)
location: "Kochi" | "Thiruvananthapuram"   (only if the question names an office or place)
department: "Engineering" | "Sales" | "HR"   (only if the question is about one department's rules)
Leave out any key the question does not need. Question: """

_PLACES = {"kochi": "Kochi", "kakkanad": "Kochi", "infopark": "Kochi", "vyttila": "Kochi", "ernakulam": "Kochi",
           "thiruvananthapuram": "Thiruvananthapuram", "trivandrum": "Thiruvananthapuram", "tvm": "Thiruvananthapuram",
           "technopark": "Thiruvananthapuram", "kazhakkoottam": "Thiruvananthapuram"}
_DEPTS = {"on-call": "Engineering", "oncall": "Engineering", "engineering": "Engineering", "engineer": "Engineering",
          "incentive": "Sales", "sales": "Sales", "commission": "Sales"}


def course_llm_filters(question):
    """Course stand-in for the LLM call (rules, offline). Real projects send FILTER_PROMPT to a model with
    structured output. The stand-in makes the same kind of mistakes on purpose: see the demo."""
    q = question.lower()
    out = {}
    if re.search(r"\b(old|previous|last year|2025|v3\.1)\b", q):
        out["status"] = "superseded"
    else:
        out["status"] = "current"
    for w, place in _PLACES.items():
        if w in q:
            out["location"] = place
    for w, d in _DEPTS.items():
        if w in q:
            out["department"] = d
    if "office" in q and "location" not in out:
        out["location"] = "Kochi" if "main" in q else "Thiruvanthapuram"      # a typo, as models sometimes make
    return json.dumps(out)


def extract_filters(question, llm=course_llm_filters):
    """Returns (filters_dict, problem). problem is None when the LLM's JSON passed the check."""
    raw = llm(question)
    try:
        f = Filters.model_validate_json(raw)
        return f.model_dump(exclude_none=True), None
    except ValidationError as e:
        safe = {"status": "current"}          # fall back to the safe default, and say so
        return safe, f"rejected {raw}: {e.errors()[0]['msg']}"
