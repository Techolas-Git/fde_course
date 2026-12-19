-- Currency alert demo: one row per rate we fetch
CREATE TABLE IF NOT EXISTS rates (
    id          SERIAL PRIMARY KEY,
    currency    TEXT NOT NULL,              -- 'INR' means: how many rupees for 1 USD
    rate        NUMERIC(10, 4) NOT NULL,
    fetched_at  TIMESTAMP NOT NULL DEFAULT now()
);
