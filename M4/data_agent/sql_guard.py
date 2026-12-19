"""Layer 2 of SQL safety: check the model's SQL BEFORE it reaches the database.

The read-only database user (layer 1) is the real wall. This check is the second
wall: it blocks anything that isn't a single SELECT, with a clear message the model
can learn from. Layer 3 (row limit + timeout) is in agent_tools.run_sql.
"""
import re


class UnsafeSQL(ValueError):
    pass


FORBIDDEN = ["insert", "update", "delete", "merge", "drop", "alter", "create", "truncate", "grant", "revoke",
             "copy", "call", "do", "execute", "prepare", "vacuum", "analyze", "set", "reset", "lock",
             "listen", "notify", "comment", "security", "refresh", "pg_sleep", "pg_read_file",
             "pg_read_binary_file", "lo_import", "lo_export", "dblink", "pg_terminate_backend"]
ALLOWED_TABLES = {"sales", "branches", "products"}


def _strip(sql: str) -> str:
    sql = re.sub(r"--[^\n]*", " ", sql)                 # -- line comments
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)    # /* block comments */
    return sql.strip()


def _outside_strings(sql: str) -> str:
    return re.sub(r"'(?:[^']|'')*'", "''", sql)       # blank out 'string literals' so "Delete" in a name is fine


def check_sql(sql: str) -> str:
    """Return the cleaned query if it is ONE read-only SELECT; raise UnsafeSQL otherwise.

    TODO (M4.11, Exercise D2). Build it in small steps with Claude Code, one test at a time:
      1. strip comments (_strip), then a trailing ';'
      2. blank out string literals (_outside_strings) so 'Delete me chips' is fine
      3. any ';' left inside -> UnsafeSQL("only ONE statement")
      4. must start with SELECT or WITH
      5. no FORBIDDEN word anywhere (as a whole word)
      6. only tables in ALLOWED_TABLES after FROM / JOIN (careful: EXTRACT(MONTH FROM x) is not a table)
    Run: python3 -m pytest data_agent/tests -q
    """
    raise NotImplementedError("write check_sql")
