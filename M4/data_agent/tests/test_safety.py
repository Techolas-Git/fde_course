"""STARTER tests: make them pass (then add your own). Safety tests for the data analyst agent. Needs PostgreSQL with setup_kayal.sql + readonly_user.sql loaded.
    python3 -m pytest data_agent/tests -q
"""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from data_agent.agent_tools import MAX_ROWS, db, run_sql
from data_agent.sql_guard import UnsafeSQL, check_sql
from data_agent.run_eval import check
from coursedb import DBError


# ── Layer 1: the database user itself can't write (Exercise D1) ──────────────
def test_readonly_user_cannot_delete():
    with pytest.raises(DBError, match="read-only transaction|permission denied"):
        db().query("DELETE FROM sales WHERE branch_id = 'B6'")        # NO guard, NO read_only flag: the role stops it


def test_readonly_user_cannot_create_table():
    with pytest.raises(DBError):
        db().query("CREATE TABLE hack (x int)")


# ── Layer 2: the query check (Exercise D2) ──────────────────────────────────
@pytest.mark.parametrize("bad", [
    "DELETE FROM sales",
    "SELECT 1; DROP TABLE sales",
    "SELECT 1; SELECT 2",
    "WITH x AS (DELETE FROM sales RETURNING *) SELECT * FROM x",
    "SELECT pg_sleep(10)",
    "SELECT * FROM pg_shadow",
    "UPDATE products SET unit_price = 1",
    "/* hi */ TRUNCATE sales",
])
def test_guard_blocks(bad):
    with pytest.raises(UnsafeSQL):
        check_sql(bad)


@pytest.mark.parametrize("good", [
    "SELECT COUNT(*) FROM sales;",
    "SELECT product FROM products WHERE product = 'Delete me chips'",
    "WITH m AS (SELECT branch_id, SUM(amount) a FROM sales GROUP BY 1) SELECT * FROM m JOIN branches USING (branch_id)",
    "SELECT EXTRACT(MONTH FROM sale_date) AS m, SUM(amount) FROM sales GROUP BY 1",
])
def test_guard_allows(good):
    assert check_sql(good)


# ── Layer 3: row limit and timeout (Exercise D3) ────────────────────────────
def test_row_limit():
    out = run_sql("SELECT sale_id FROM sales")
    assert len(out["rows"]) == MAX_ROWS and out["truncated"] is True


def test_timeout_stops_slow_query():
    with pytest.raises(DBError, match="statement timeout"):
        db().query("SELECT pg_sleep(5)", timeout_ms=1000, read_only=True)


# ── the eval checker ─────────────────────────────────────────────────────────
def test_eval_number_check_ignores_indian_commas():
    assert check({"type": "number", "answer": 6686555}, "The chain made ₹66,86,555 in 2025.")
    assert not check({"type": "number", "answer": 82280}, "₹79,645")
