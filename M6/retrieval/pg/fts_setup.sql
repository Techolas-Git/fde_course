-- M6.07: keyword search inside PostgreSQL (built in, no extension needed).
-- A generated tsvector column + a GIN index; ts_rank_cd ranks like BM25 (not identical).
-- PostgreSQL has no Malayalam text-search configuration (checked on PostgreSQL 16, 17 Dec 2026):
-- use 'simple' (lower-case, no stemming) for Malayalam and Manglish text.
DROP TABLE IF EXISTS hr_chunks CASCADE;
CREATE TABLE hr_chunks (
  id          int PRIMARY KEY,
  doc         text NOT NULL,
  section_no  int,
  section     text,
  status      text,
  location    text,
  department  text,
  access      text[] NOT NULL,          -- M6.08: who may see this chunk
  body        text NOT NULL,
  tsv_en      tsvector GENERATED ALWAYS AS (to_tsvector('english', coalesce(section,'') || ' ' || body)) STORED,
  tsv_simple  tsvector GENERATED ALWAYS AS (to_tsvector('simple',  coalesce(section,'') || ' ' || body)) STORED
);
CREATE INDEX hr_chunks_tsv_en ON hr_chunks USING gin (tsv_en);
CREATE INDEX hr_chunks_access ON hr_chunks USING gin (access);
