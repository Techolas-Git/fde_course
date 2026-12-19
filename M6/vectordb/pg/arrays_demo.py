"""M6.01: the same similarity search in PLAIN PostgreSQL (no extension), using float8[] arrays and a SQL function.

Why: it shows exactly what pgvector does for you (a vector type, a distance operator, an index), and it runs
on any PostgreSQL if pgvector isn't installed yet. It is exact and slow: fine for 25 rows, not for 1 million.

Run:  PGHOST=... PGPORT=... PGUSER=... python3 vectordb/pg/arrays_demo.py  (database: hr)
      (needs hr_demo/hr.db: run `python3 hr_demo/hr_assistant.py ingest` first)
"""
import os, sqlite3, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from ragkit.embed import CourseEmbedder

emb = CourseEmbedder.load("models/course_embedder.pkl")
rows = sqlite3.connect("hr_demo/hr.db").execute("SELECT doc_id, page, section, text, embedding FROM chunks").fetchall()


def arr(v):
    """Python vector -> PostgreSQL array literal '{0.1,0.2,...}'."""
    v = np.frombuffer(v, np.float32) if isinstance(v, bytes) else v
    return "{" + ",".join(f"{x:.6f}" for x in v) + "}"


def q(s):
    return "'" + s.replace("'", "''") + "'"


sql = ["""
DROP TABLE IF EXISTS policy_chunks_arr;
CREATE TABLE policy_chunks_arr (id serial PRIMARY KEY, doc text, page int, section text, body text, embedding float8[]);
-- cosine similarity of two arrays, written in SQL
CREATE OR REPLACE FUNCTION cosine_sim(a float8[], b float8[]) RETURNS float8 LANGUAGE sql IMMUTABLE AS $$
  SELECT sum(x * y) / (sqrt(sum(x * x)) * sqrt(sum(y * y)))
  FROM unnest(a, b) AS t(x, y)
$$;"""]
for d, p, sec, body, e in rows:
    sql.append(f"INSERT INTO policy_chunks_arr(doc, page, section, body, embedding) VALUES ({q(d)}, {p}, {q(sec)}, {q(body)}, {q(arr(e))});")
question = "What is the hotel limit per night in a metro city?"
qv = arr(emb.embed([question])[0])
sql.append("SELECT count(*) AS chunks_loaded FROM policy_chunks_arr;")
sql.append(f"\\echo 'Question: {question}'")
sql.append(f"""SELECT doc, page, left(body, 48) AS start_of_chunk, round(cosine_sim(embedding, {q(qv)})::numeric, 3) AS similarity
FROM policy_chunks_arr ORDER BY cosine_sim(embedding, {q(qv)}) DESC LIMIT 3;""")
res = subprocess.run(["psql", "-X", "-q", "-d", os.environ.get("PGDATABASE", "hr"), "-v", "ON_ERROR_STOP=1"],
                     input="\n".join(sql), text=True, capture_output=True)
print(res.stdout or res.stderr)
