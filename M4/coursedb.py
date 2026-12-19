"""A tiny database helper used by every M4.11–M4.15 example.

    from coursedb import connect
    db = connect("postgresql://analyst_ro:ro_pw_change_me@localhost/kayal")
    cols, rows = db.query("SELECT branch FROM branches WHERE district = %(d)s", {"d": "Ernakulam"})

It uses psycopg (pip install "psycopg[binary]") when it is installed. If it isn't,
it falls back to running the `psql` program, so the examples still work on a lab PC
with PostgreSQL but no Python driver. Both paths return the same thing:
(column names, list of row tuples). Values come back as Python types with psycopg,
and as strings with psql (the agent turns them into text for the model anyway).
"""
import csv
import io
import os
import re
import subprocess


class DBError(Exception):
    """Any database error, with PostgreSQL's own message."""


class _Psycopg:
    def __init__(self, dsn):
        import psycopg
        self.psycopg = psycopg
        self.conn = psycopg.connect(dsn, autocommit=True)

    def query(self, sql, params=None, timeout_ms=None, read_only=False):
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    if read_only:
                        cur.execute("SET TRANSACTION READ ONLY")
                    if timeout_ms:
                        cur.execute(f"SET LOCAL statement_timeout = {int(timeout_ms)}")
                    cur.execute(sql, params or {})
                    if cur.description is None:
                        return [], []
                    return [c.name for c in cur.description], cur.fetchall()
        except self.psycopg.Error as e:
            raise DBError(str(e).strip().splitlines()[0]) from e


class _Psql:
    """Fallback: run `psql` for each query. Parameters become psql variables (:'name')."""

    def __init__(self, dsn):
        self.dsn = dsn

    def query(self, sql, params=None, timeout_ms=None, read_only=False):
        args = ["psql", self.dsn, "-X", "-q", "--csv", "-v", "ON_ERROR_STOP=1"]
        for k, v in (params or {}).items():
            args += ["-v", f"{k}={v}"]
        body = re.sub(r"%\((\w+)\)s", r":'\1'", sql).rstrip().rstrip(";")
        script = "BEGIN" + (" READ ONLY" if read_only else "") + ";\n"
        if timeout_ms:
            script += f"SET LOCAL statement_timeout = {int(timeout_ms)};\n"
        script += body + ";\nCOMMIT;\n"
        p = subprocess.run(args, input=script, capture_output=True, text=True)
        if p.returncode != 0:
            err = [l for l in p.stderr.splitlines() if "ERROR" in l] or p.stderr.splitlines() or ["unknown error"]
            raise DBError(re.sub(r"^psql:.*?ERROR:\s*", "ERROR:  ", err[0]).strip())
        out = p.stdout.strip()
        if not out:
            return [], []
        rows = list(csv.reader(io.StringIO(out)))
        return rows[0], [tuple(r) for r in rows[1:]]


def connect(dsn=None):
    dsn = dsn or os.environ["DATABASE_URL"]
    try:
        return _Psycopg(dsn)
    except ImportError:
        return _Psql(dsn)
