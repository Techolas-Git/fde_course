-- M6.01: pgvector inside PostgreSQL.
-- Needs the pgvector extension installed on the server (an admin step: see the Setup Guide).
-- Run:  psql -d hr -f vectordb/pg/pgvector_setup.sql

CREATE EXTENSION IF NOT EXISTS vector;          -- the extension is called "vector", not "pgvector"

DROP TABLE IF EXISTS policy_chunks;
CREATE TABLE policy_chunks (
  id         bigserial PRIMARY KEY,
  doc        text NOT NULL,          -- which file
  page       int  NOT NULL,          -- which page: citations need this
  section    text,
  body       text NOT NULL,
  embedding  vector(128)             -- 128 numbers for the course embedder; 1024 for bge-m3, 1536 for text-embedding-3-small
);

-- Approximate nearest-neighbour index. Use the operator class that matches the distance you query with:
--   vector_cosine_ops  <=>  cosine distance (1 - cosine similarity)   <- what we use
--   vector_l2_ops      <->  straight-line (Euclidean) distance
--   vector_ip_ops      <#>  negative inner product
CREATE INDEX policy_chunks_hnsw ON policy_chunks USING hnsw (embedding vector_cosine_ops);

-- Load rows with load_pgvector.py, then search: the 3 chunks closest to a question vector
-- SELECT doc, page, left(body, 60), 1 - (embedding <=> :'q') AS similarity
-- FROM policy_chunks ORDER BY embedding <=> :'q' LIMIT 3;

-- Check the index is used (look for "Index Scan using policy_chunks_hnsw"):
-- EXPLAIN SELECT id FROM policy_chunks ORDER BY embedding <=> :'q' LIMIT 3;
-- Note: with only ~25 rows PostgreSQL may prefer a plain scan; the index matters from thousands of rows up.
-- More accuracy, a little slower:  SET hnsw.ef_search = 100;   (default 40)
