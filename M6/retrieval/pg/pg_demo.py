"""M6.07 + M6.08 on real PostgreSQL: full-text keyword search, then row-level security.

    python3 retrieval/pg/pg_demo.py load      # create hr_chunks from the structure chunks (needs a database)
    python3 retrieval/pg/pg_demo.py fts       # keyword search with ts_rank_cd; 'english' vs 'simple'
    python3 retrieval/pg/pg_demo.py rls       # the same SELECT as three users; the database filters the rows

Connection: the usual PostgreSQL variables (PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import psycopg
from common import corpus
from ragkit.chunking import chunk_corpus
from ragkit.access import load_users

HERE = os.path.dirname(__file__)


def connect(**kw):
    return psycopg.connect(autocommit=True, **kw)


def load():
    con = connect()
    con.execute(open(os.path.join(HERE, "fts_setup.sql")).read())
    rows = [(c["id"], c["doc"], c["section_no"], c["section"], c["status"], c.get("location"), c.get("department"),
             c["access"], c["text"]) for c in chunk_corpus(corpus(), "structure")]
    with con.cursor() as cur:
        cur.executemany("INSERT INTO hr_chunks(id, doc, section_no, section, status, location, department, access, body)"
                        " VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)", rows)
    con.execute(open(os.path.join(HERE, "rls_setup.sql")).read())
    print("loaded", con.execute("SELECT count(*) FROM hr_chunks").fetchone()[0], "chunks; row-level security on")


FTS = """SELECT doc, section_no, section, round(ts_rank_cd(tsv_en, q)::numeric, 3) AS rank
         FROM hr_chunks, websearch_to_tsquery('english', %s) q
         WHERE tsv_en @@ q AND status = 'current'
         ORDER BY rank DESC LIMIT 3"""


def fts():
    con = connect()
    for q in ["Form 12B", "LTA claim", "doctor's note"]:
        rows = con.execute(FTS, (q,)).fetchall()
        print(f"Q: {q}")
        for r in rows:
            print(f"   {r[3]}  {r[0]} s{r[1]} {r[2]}")
        if not rows:
            print("   (no rows: none of the words appear, keyword search can't find paraphrases)")
    print("\n'english' stems words; 'simple' only lower-cases them:")
    for cfg in ["english", "simple"]:
        print(f"   {cfg:8s}", con.execute("SELECT to_tsvector(%s::regconfig, 'Claims submitted within 30 days')", (cfg,)).fetchone()[0])
    print("   simple  ", con.execute("SELECT to_tsvector('simple', 'അവധി അപേക്ഷ leave apply cheyyanam')").fetchone()[0])


def rls():
    users = load_users()
    sql = "SELECT count(*), count(*) FILTER (WHERE doc = 'salary_bands_2026.md') FROM hr_chunks"
    print("Same query for everyone:", sql, "\n")
    con = connect()
    con.execute("SET ROLE rag_app")        # act as the app's own role (on a server: connect as rag_app)
    for uid, u in users.items():
        con.execute("SELECT set_config('app.groups', %s, false)", (",".join(u["groups"]),))
        total, salary = con.execute(sql).fetchone()
        print(f"   {u['name']:38s} sees {total:2d} chunks, salary-band chunks: {salary}")
    con.execute("RESET app.groups")
    print(f"   {'(app forgot to set the groups)':38s} sees {con.execute(sql).fetchone()[0]:2d} chunks")


if __name__ == "__main__":
    {"load": load, "fts": fts, "rls": rls}[sys.argv[1]]()
