-- F1.16 lesson: our first tables (run with:  psql -f sql/01_subscribers.sql)
-- A table is like a spreadsheet with strict rules: every column has a name and a data type.

DROP TABLE IF EXISTS subscribers;
DROP TABLE IF EXISTS cities;

CREATE TABLE cities (
    id        SERIAL PRIMARY KEY,          -- SERIAL = PostgreSQL numbers the rows for us: 1, 2, 3 ...
    name      TEXT NOT NULL UNIQUE,        -- NOT NULL = must have a value; UNIQUE = no two rows the same
    district  TEXT NOT NULL
);

CREATE TABLE subscribers (
    id          SERIAL PRIMARY KEY,
    name        TEXT NOT NULL,
    chat_id     BIGINT NOT NULL UNIQUE,    -- Telegram chat ids are big numbers, so BIGINT
    city_id     INTEGER REFERENCES cities(id),  -- points at a row in cities (a "foreign key")
    joined_on   DATE NOT NULL DEFAULT CURRENT_DATE,
    max_temp    NUMERIC(4,1) DEFAULT 35.0  -- alert me above this temperature
);

INSERT INTO cities (name, district) VALUES
    ('Kochi', 'Ernakulam'),
    ('Thrissur', 'Thrissur'),
    ('Kozhikode', 'Kozhikode'),
    ('Palakkad', 'Palakkad');

INSERT INTO subscribers (name, chat_id, city_id, joined_on, max_temp) VALUES
    ('Anjali Menon',   123456789, 1, '2026-11-02', 34.0),
    ('Rahul Nair',     987654321, 1, '2026-11-05', 35.0),
    ('Fathima Beevi',  555000111, 3, '2026-11-09', 33.5),
    ('Arjun Pillai',   444333222, 2, '2026-11-12', 35.0),
    ('Sneha Varghese', 222111000, 4, '2026-11-20', 37.0),
    ('Vishnu Das',     777888999, NULL, '2026-11-22', 35.0);
