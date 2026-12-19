-- To-do app table.  Run:  psql "$DATABASE_URL" -f schema.sql
CREATE TABLE IF NOT EXISTS todos (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(200) NOT NULL CHECK (length(trim(title)) > 0),
    done        BOOLEAN NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
