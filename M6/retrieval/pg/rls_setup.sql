-- M6.08: row-level security. The DATABASE refuses to return rows the user may not see,
-- even if the application code forgets the WHERE clause.
-- The app sets the user's groups at the start of each request:  SET app.groups = 'all,dept:Engineering';
DO $$ BEGIN                                     -- the role the RAG app connects as (not a superuser);
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'rag_app') THEN CREATE ROLE rag_app LOGIN; END IF;
END $$;                                         -- created once, so the demo is safe to run again
GRANT SELECT ON hr_chunks TO rag_app;
ALTER TABLE hr_chunks ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS chunks_by_group ON hr_chunks;
CREATE POLICY chunks_by_group ON hr_chunks FOR SELECT TO rag_app
  USING (access && string_to_array(current_setting('app.groups', true), ','));
