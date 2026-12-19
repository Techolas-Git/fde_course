"""Permission-aware retrieval (M6.08).

Rule 1: every chunk carries "access": the groups allowed to see it, copied from its document at ingestion.
Rule 2: filter by the user's groups INSIDE THE SEARCH (the database query), before anything reaches the LLM.
Rule 3: never ask the LLM to hide things. A prompt that says "don't mention salaries" is a request, not a lock.

Groups used in the course data:  "all", "manager", "hr", "dept:Engineering", "dept:Sales", "dept:HR".
A user sees a chunk if they share at least one group with it.
"""
import json


def load_users(path="data/hr_corpus/users.json"):
    return json.load(open(path))


def can_see(chunk, user):
    return bool(set(chunk.get("access", [])) & set(user["groups"]))


def visible(chunks, user):
    return [c for c in chunks if can_see(c, user)]


def sql_filter(user):
    """The same rule as SQL for PostgreSQL (chunks.access is a text[] column): && means 'overlaps'."""
    return "access && %s::text[]", (user["groups"],)
