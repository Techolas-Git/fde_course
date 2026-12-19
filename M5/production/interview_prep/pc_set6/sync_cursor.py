"""Practical Coding Set 6: a cursor-based sync with resume.  Fill in the 3 TODOs, then run:  python3 -m pytest -q

fetch(cursor)  -> {"items": [...], "next": cursor or None}     one page from the source system
upsert(item)   -> None; may raise TemporaryError                 write to the target (safe to repeat)
store          -> a dict you keep between runs: {"cursor": ..., "failures": {id: tries}, "parked": [ids]}
"""


class TemporaryError(Exception):
    pass


MAX_TRIES = 3


def pages(fetch, cursor=None):
    """TODO 1: yield (items, next_cursor) for every page, starting after `cursor`, until next is None."""
    raise NotImplementedError


def sync(fetch, upsert, store, crash_after=None):
    """TODO 2 + 3:
    - first retry every id in store["failures"] (you'll need the item: keep it in store["pending"][id])
    - then read pages after store["cursor"]; upsert each item
    - a TemporaryError adds 1 to store["failures"][id]; at MAX_TRIES move the id to store["parked"]
    - after EACH page set store["cursor"] = that page's next cursor (or the last item's id if next is None)
    - if crash_after is set, raise RuntimeError("crash") after that many items (before the page is saved)
    Return a dict: {"done": n, "failed": n, "parked": n}
    """
    raise NotImplementedError
