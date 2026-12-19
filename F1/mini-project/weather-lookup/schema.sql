CREATE TABLE IF NOT EXISTS searches (
    id           SERIAL PRIMARY KEY,
    city         TEXT NOT NULL,
    region       TEXT,
    temp_now     NUMERIC(4, 1),
    searched_at  TIMESTAMP NOT NULL DEFAULT now()
);
