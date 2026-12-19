"""M6.01: load the HR chunks into pgvector and search them from Python.

Needs: pip install "psycopg[binary]" pgvector numpy, and CREATE EXTENSION vector on the database.
Run:   DATABASE_URL=postgresql://user:pass@host:5432/hr python3 vectordb/pg/load_pgvector.py
"""
import os, sqlite3, sys, time
import numpy as np
import psycopg
from pgvector.psycopg import register_vector
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from ragkit.embed import CourseEmbedder

emb = CourseEmbedder.load("models/course_embedder.pkl")
rows = sqlite3.connect("hr_demo/hr.db").execute("SELECT doc_id, page, section, text, embedding FROM chunks").fetchall()

with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
    conn.execute(open(os.path.join(os.path.dirname(__file__), "pgvector_setup.sql")).read())
    register_vector(conn)
    with conn.cursor() as cur:
        cur.executemany("INSERT INTO policy_chunks(doc, page, section, body, embedding) VALUES (%s,%s,%s,%s,%s)",
                        [(d, p, s, b, np.frombuffer(e, np.float32)) for d, p, s, b, e in rows])
    print("rows:", conn.execute("SELECT count(*) FROM policy_chunks").fetchone()[0])
    qv = emb.embed(["What is the hotel limit per night in a metro city?"])[0]
    t0 = time.perf_counter()
    for d, p, start, sim in conn.execute(
            "SELECT doc, page, left(body, 48), 1 - (embedding <=> %s) FROM policy_chunks ORDER BY embedding <=> %s LIMIT 3",
            (qv, qv)):
        print(f"{d:36s} p{p}  {sim:.3f}  {start}")
    print(f"query time {1000 * (time.perf_counter() - t0):.1f} ms")
