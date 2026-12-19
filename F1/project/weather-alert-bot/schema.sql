CREATE TABLE IF NOT EXISTS subscribers (
    id          SERIAL PRIMARY KEY,
    name        TEXT NOT NULL,
    chat_id     BIGINT NOT NULL UNIQUE,
    city        TEXT NOT NULL,
    joined_at   TIMESTAMP NOT NULL DEFAULT now()
);
