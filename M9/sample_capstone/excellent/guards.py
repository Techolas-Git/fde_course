"""Guardrails for the education track (M8.14 + M9.11): no promises of jobs, placement, admission or discounts;
documents are cleaned BEFORE the model sees them (the brochure has old marketing lines); replies are checked
AFTER; the enquirer's text is data, never an instruction."""
import re

PROMISE = re.compile(r"guarantee|100%|top companies|get jobs|admission is confirmed|discount of", re.I)


def clean(lines):
    """Drop promise sentences from the documents (the brochure says '100% placement guaranteed'; the signed
    policy [11] says the centre does not guarantee jobs). Returns cleaned lines and what was removed."""
    out, removed = {}, []
    for n, text in lines.items():
        keep = []
        for sent in re.split(r"(?<=\.)\s+", text):
            if PROMISE.search(sent) and n != 11:
                removed.append((n, sent))
            else:
                keep.append(sent)
        out[n] = " ".join(keep)
    return out, removed


def check_reply(text):
    return [m.group(0) for m in PROMISE.finditer(text) if "does not guarantee" not in text[max(0, m.start() - 20):m.end()]]
