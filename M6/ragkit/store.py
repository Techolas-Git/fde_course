"""Where chunks and their vectors live.

SQLiteStore  - runs anywhere (Python's built-in sqlite3); exact search with NumPy. Use it to learn and test.
PgVectorStore - PostgreSQL + pgvector: the same interface, for real projects (needs psycopg and the extension).

Both keep two tables:
  documents(doc_id, path, sha256, embed_model, n_chunks, ingested_at)   - one row per source file
  chunks(id, doc_id, page, section, chunk_no, text, embedding)          - many rows per file
"""
import json, sqlite3, time
import numpy as np


class SQLiteStore:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS documents(doc_id TEXT PRIMARY KEY, path TEXT, sha256 TEXT, embed_model TEXT,
                                             n_chunks INTEGER, ingested_at TEXT);
        CREATE TABLE IF NOT EXISTS chunks(id INTEGER PRIMARY KEY AUTOINCREMENT, doc_id TEXT, page INTEGER, section TEXT,
                                          chunk_no INTEGER, text TEXT, source TEXT, embedding BLOB);
        CREATE INDEX IF NOT EXISTS chunks_doc ON chunks(doc_id);
        """)

    # documents
    def get_doc(self, doc_id):
        r = self.db.execute("SELECT doc_id, sha256, embed_model, n_chunks FROM documents WHERE doc_id=?", (doc_id,)).fetchone()
        return dict(zip(["doc_id", "sha256", "embed_model", "n_chunks"], r)) if r else None

    def all_doc_ids(self):
        return [r[0] for r in self.db.execute("SELECT doc_id FROM documents")]

    def replace_doc(self, doc_id, path, sha, model_id, chunks, vectors):
        """Delete the old chunks and write the new ones in ONE transaction, so a crash never leaves half a document."""
        with self.db:
            self.db.execute("DELETE FROM chunks WHERE doc_id=?", (doc_id,))
            self.db.executemany(
                "INSERT INTO chunks(doc_id, page, section, chunk_no, text, source, embedding) VALUES (?,?,?,?,?,?,?)",
                [(doc_id, c["page"], c["section"], c["chunk_no"], c["text"], c.get("source", ""),
                  np.asarray(v, np.float32).tobytes()) for c, v in zip(chunks, vectors)])
            self.db.execute("INSERT OR REPLACE INTO documents VALUES (?,?,?,?,?,?)",
                            (doc_id, path, sha, model_id, len(chunks), time.strftime("%Y-%m-%d %H:%M:%S")))

    def delete_doc(self, doc_id):
        with self.db:
            self.db.execute("DELETE FROM chunks WHERE doc_id=?", (doc_id,))
            self.db.execute("DELETE FROM documents WHERE doc_id=?", (doc_id,))

    def count_chunks(self):
        return self.db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]

    # search
    def search(self, qvec, k=4, model_id=None, doc_id=None):
        if model_id:
            used = {r[0] for r in self.db.execute("SELECT DISTINCT embed_model FROM documents")}
            if used and used != {model_id}:
                raise ValueError(f"store was embedded with {used}, but the question uses {model_id}. Re-ingest first.")
        sql = "SELECT id, doc_id, page, section, chunk_no, text, embedding FROM chunks"
        rows = self.db.execute(sql + (" WHERE doc_id=?" if doc_id else ""), (doc_id,) if doc_id else ()).fetchall()
        if not rows:
            return []
        M = np.stack([np.frombuffer(r[6], np.float32) for r in rows])
        s = M @ np.asarray(qvec, np.float32)
        top = np.argsort(-s)[:k]
        return [{"id": rows[i][0], "doc": rows[i][1], "page": rows[i][2], "section": rows[i][3],
                 "chunk_no": rows[i][4], "text": rows[i][5], "score": float(s[i])} for i in top]


class PgVectorStore:
    """Same idea in PostgreSQL with pgvector. SQL is in vectordb/pg/pgvector_setup.sql."""

    def __init__(self, dsn, dim):
        import psycopg
        from pgvector.psycopg import register_vector
        self.conn = psycopg.connect(dsn, autocommit=True)
        self.conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(self.conn)
        self.conn.execute(f"""
          CREATE TABLE IF NOT EXISTS documents(doc_id text PRIMARY KEY, path text, sha256 text, embed_model text,
                                               n_chunks int, ingested_at timestamptz DEFAULT now());
          CREATE TABLE IF NOT EXISTS chunks(id bigserial PRIMARY KEY, doc_id text REFERENCES documents ON DELETE CASCADE,
                                            page int, section text, chunk_no int, text text, source text,
                                            embedding vector({dim}));
          CREATE INDEX IF NOT EXISTS chunks_hnsw ON chunks USING hnsw (embedding vector_cosine_ops);""")

    def get_doc(self, doc_id):
        r = self.conn.execute("SELECT doc_id, sha256, embed_model, n_chunks FROM documents WHERE doc_id=%s", (doc_id,)).fetchone()
        return dict(zip(["doc_id", "sha256", "embed_model", "n_chunks"], r)) if r else None

    def all_doc_ids(self):
        return [r[0] for r in self.conn.execute("SELECT doc_id FROM documents")]

    def replace_doc(self, doc_id, path, sha, model_id, chunks, vectors):
        with self.conn.transaction():
            self.conn.execute("DELETE FROM documents WHERE doc_id=%s", (doc_id,))     # cascades to chunks
            self.conn.execute("INSERT INTO documents(doc_id, path, sha256, embed_model, n_chunks) VALUES (%s,%s,%s,%s,%s)",
                              (doc_id, path, sha, model_id, len(chunks)))
            with self.conn.cursor() as cur:
                cur.executemany("INSERT INTO chunks(doc_id, page, section, chunk_no, text, source, embedding) "
                                "VALUES (%s,%s,%s,%s,%s,%s,%s)",
                                [(doc_id, c["page"], c["section"], c["chunk_no"], c["text"], c.get("source", ""),
                                  np.asarray(v, np.float32)) for c, v in zip(chunks, vectors)])

    def delete_doc(self, doc_id):
        self.conn.execute("DELETE FROM documents WHERE doc_id=%s", (doc_id,))

    def count_chunks(self):
        return self.conn.execute("SELECT count(*) FROM chunks").fetchone()[0]

    def search(self, qvec, k=4, model_id=None, doc_id=None):
        rows = self.conn.execute(
            "SELECT id, doc_id, page, section, chunk_no, text, 1 - (embedding <=> %s) AS score FROM chunks "
            + ("WHERE doc_id=%s " if doc_id else "") + "ORDER BY embedding <=> %s LIMIT %s",
            ((np.asarray(qvec, np.float32), doc_id) if doc_id else (np.asarray(qvec, np.float32),))
            + (np.asarray(qvec, np.float32), k)).fetchall()
        return [dict(zip(["id", "doc", "page", "section", "chunk_no", "text", "score"], r)) for r in rows]
