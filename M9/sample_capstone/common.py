"""Shared bits for the three sample versions: docs, the course model, rupee costs, Indian number format."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
M9 = HERE.parent
for p in (M9, M9 / "shared"):
    sys.path.insert(0, str(p))
from gateway.course_model import complete       # noqa: E402  (the course stand-in model from M8)

PRICE_IN, PRICE_OUT, USD_INR = 0.10, 0.50, 93    # small hosted model, US$ per 1M tokens; course rate Rs 93/US$


def rupees(usage):
    return (usage["prompt_tokens"] * PRICE_IN + usage["completion_tokens"] * PRICE_OUT) / 1e6 * USD_INR


def doc_lines():
    """The centre's documents as numbered lines: {n: text}."""
    out = {}
    for f in ("course_guide.md", "policies.md"):
        for m in re.finditer(r"^\[(\d+)\] (.+)$", (HERE / "docs" / f).read_text(), re.M):
            out[int(m.group(1))] = m.group(2)
    return out


def inr(n):
    """14000 -> '14,000' (Indian grouping)."""
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    return ",".join([head] + parts + [tail]) if head else ",".join(parts + [tail])
