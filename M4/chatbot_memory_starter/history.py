"""TODO (step 2 of SPEC.md): write the tests first, then ask your AI tool for trim()."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from llm import Message
from llm.fake import rough_tokens

MAX_HISTORY_TOKENS = 1500


def to_messages(rows):
    return [Message(role, content) for role, content in rows]


def trim(messages, max_tokens=MAX_HISTORY_TOKENS, count=rough_tokens):
    """Newest messages that fit in max_tokens; never empty; starts with a user message."""
    raise NotImplementedError("Step 2: write tests/test_trim.py first, then implement this")
