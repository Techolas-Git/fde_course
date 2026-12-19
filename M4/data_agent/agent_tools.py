"""The data analyst agent's 3 tools, each with ONE job.

list_tables      what tables exist, with row counts and what each holds
describe_table   one table's columns, types and 3 example rows
run_sql          run ONE checked SELECT as the read-only user, with a row limit and a timeout
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))           # M4/ (for data_agent.* and llm/)
for p in (os.path.join(os.path.dirname(os.path.dirname(HERE)), "M4"),):   # the course code: llm/, coursedb.py
    if os.path.isdir(p):
        sys.path.insert(0, p)
from coursedb import DBError, connect
from llm.tools import Tool
from data_agent.sql_guard import ALLOWED_TABLES, check_sql

DSN = os.getenv("ANALYST_DB", "postgresql://analyst_ro:ro_pw_change_me@localhost/kayal")   # LAYER 1: read-only user
MAX_ROWS = 50            # LAYER 3: the model never gets more than this
TIMEOUT_MS = 3000        # LAYER 3: and no query runs longer than this
AUDIT = []               # LAYER 4: every query the agent ran, shown to the user and logged
_db = None


def db():
    global _db
    _db = _db or connect(DSN)
    return _db


def list_tables() -> dict:
    cols, rows = db().query(
        "SELECT c.relname, c.reltuples::bigint, obj_description(c.oid) FROM pg_class c "
        "JOIN pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'public' AND c.relkind = 'r' "
        "ORDER BY 1", read_only=True, timeout_ms=TIMEOUT_MS)
    return {"tables": [{"table": r[0], "about_rows": int(float(r[1])), "about": r[2]} for r in rows
                       if r[0] in ALLOWED_TABLES]}


def describe_table(table: str) -> dict:
    if table not in ALLOWED_TABLES:                      # never put a model-chosen name into SQL unchecked
        raise ValueError(f"unknown table {table!r}; choose from {sorted(ALLOWED_TABLES)}")
    _, cols = db().query(
        "SELECT column_name, data_type FROM information_schema.columns "
        "WHERE table_schema = 'public' AND table_name = %(t)s ORDER BY ordinal_position",
        {"t": table}, read_only=True, timeout_ms=TIMEOUT_MS)
    names, sample = db().query(f"SELECT * FROM {table} LIMIT 3", read_only=True, timeout_ms=TIMEOUT_MS)
    return {"table": table, "columns": [{"name": c, "type": t} for c, t in cols],
            "example_rows": [dict(zip(names, map(str, r))) for r in sample]}


def run_sql(sql: str) -> dict:
    """TODO (M4.11, Exercise D3): the 4 safety layers around ONE query.
      1. q = check_sql(sql)                                   (layer 2)
      2. wrap it: SELECT * FROM (q) AS agent_query LIMIT MAX_ROWS + 1
      3. db().query(wrapped, read_only=True, timeout_ms=TIMEOUT_MS)   (layer 3; layer 1 is the DSN user)
      4. append {"sql", "ok", ...} to AUDIT, success or failure   (layer 4)
      5. return {"sql", "columns", "rows" (at most MAX_ROWS), "truncated"}
    """
    raise NotImplementedError("write run_sql")


TOOLS = [
    Tool("list_tables",
         "List the tables in the Kayal Mart database (a Kerala shop chain, all of 2025), with about how many rows "
         "each has and what it holds. Call this first if you don't know the tables.",
         {"type": "object", "properties": {}, "additionalProperties": False}, list_tables),
    Tool("describe_table",
         "Show one table's columns, their types and 3 example rows. Use it before writing SQL on a table "
         "so you use the real column names.",
         {"type": "object", "properties": {"table": {"type": "string", "enum": sorted(ALLOWED_TABLES)}},
          "required": ["table"], "additionalProperties": False}, describe_table),
    Tool("run_sql",
         "Run ONE read-only PostgreSQL SELECT on the Kayal Mart database and get the rows back (at most "
         f"{MAX_ROWS}). Only SELECT is allowed; anything else is rejected. Money is in rupees in sales.amount. "
         "Aggregate in SQL (SUM, COUNT, GROUP BY) instead of fetching many rows.",
         {"type": "object", "properties": {"sql": {"type": "string", "maxLength": 4000}},
          "required": ["sql"], "additionalProperties": False}, run_sql, timeout=5.0),
]
