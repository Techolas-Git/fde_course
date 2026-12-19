import pytest

from sync_cursor import TemporaryError, pages, sync

DATA = [{"id": f"L{i:03d}"} for i in range(1, 24)]  # 23 leads, pages of 5


def fetch(cursor):
    start = 0 if cursor is None else [d["id"] for d in DATA].index(cursor) + 1
    chunk = DATA[start:start + 5]
    nxt = chunk[-1]["id"] if start + 5 < len(DATA) else None
    return {"items": chunk, "next": nxt}


class Target:
    def __init__(self, fail_ids=(), fail_times=99):
        self.rows, self.calls, self.fail_ids, self.fail_times, self.seen = {}, 0, set(fail_ids), fail_times, {}

    def upsert(self, item):
        self.calls += 1
        if item["id"] in self.fail_ids:
            self.seen[item["id"]] = self.seen.get(item["id"], 0) + 1
            if self.seen[item["id"]] <= self.fail_times:
                raise TemporaryError("503")
        self.rows[item["id"]] = item


def new_store():
    return {"cursor": None, "failures": {}, "pending": {}, "parked": []}


def test_pages_reads_everything():
    assert sum(len(items) for items, _ in pages(fetch)) == 23


def test_full_run():
    t, s = Target(), new_store()
    assert sync(fetch, t.upsert, s)["done"] == 23 and len(t.rows) == 23


def test_resume_after_crash_without_duplicates():
    t, s = Target(), new_store()
    with pytest.raises(RuntimeError):
        sync(fetch, t.upsert, s, crash_after=12)
    assert s["cursor"] == "L010"                    # two full pages saved
    sync(fetch, t.upsert, s)
    assert len(t.rows) == 23 and t.calls == 25      # items 11-12 written twice: fine, upsert is safe to repeat


def test_failure_is_retried_next_run():
    t, s = Target(fail_ids={"L007"}, fail_times=1), new_store()
    r1 = sync(fetch, t.upsert, s)
    assert r1["failed"] == 1 and "L007" not in t.rows
    r2 = sync(fetch, t.upsert, s)
    assert "L007" in t.rows and s["failures"] == {}


def test_parked_after_three_runs():
    t, s = Target(fail_ids={"L007"}), new_store()
    for _ in range(3):
        sync(fetch, t.upsert, s)
    assert s["parked"] == ["L007"] and s["failures"] == {}
