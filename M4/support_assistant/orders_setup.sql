-- M4.11 · Nila Kart orders for the support assistant demo (made-up store, made-up customers).
-- Run as a superuser from the M4 folder:  sudo -u postgres psql -f support_assistant/orders_setup.sql
DROP DATABASE IF EXISTS nilakart;
DROP ROLE IF EXISTS support_app;
CREATE ROLE support_app LOGIN PASSWORD 'support_pw_change_me';
CREATE DATABASE nilakart;
\connect nilakart

CREATE TABLE orders (
  order_id     TEXT PRIMARY KEY CHECK (order_id ~ '^NK-[0-9]{5}$'),
  customer     TEXT NOT NULL,
  phone        TEXT NOT NULL,              -- personal data: the tool never returns it
  city         TEXT NOT NULL,
  items        TEXT NOT NULL,
  amount_inr   INT  NOT NULL,
  payment      TEXT NOT NULL,              -- UPI, card, COD
  status       TEXT NOT NULL CHECK (status IN ('placed','packed','shipped','delivered','cancelled')),
  placed_on    DATE NOT NULL,
  delivered_on DATE
);
CREATE TABLE returns (
  return_id   SERIAL PRIMARY KEY,
  order_id    TEXT NOT NULL UNIQUE REFERENCES orders,   -- UNIQUE: one return per order, so a retry can't make two
  reason      TEXT NOT NULL,
  evidence    TEXT,
  status      TEXT NOT NULL DEFAULT 'requested',
  created_at  TIMESTAMP NOT NULL DEFAULT now()
);

INSERT INTO orders VALUES
 ('NK-10231','Anjali Menon','9847012345','Kochi','Kasavu saree (1)',2450,'UPI','delivered','2026-11-20','2026-11-22'),
 ('NK-10234','Rahul Nair','9846098765','Thrissur','Banana chips 250 g (4), Filter coffee 250 g (1)',670,'COD','shipped','2026-11-28',NULL),
 ('NK-10240','Fathima Rasheed','9895011223','Kozhikode','Steel tumbler set (2)',1180,'card','delivered','2026-11-24','2026-11-27'),
 ('NK-10245','Arjun Pillai','9744055667','Bengaluru','Cardamom 50 g (3), Tea powder 500 g (2)',1000,'UPI','packed','2026-11-30',NULL),
 ('NK-10250','Meera Thomas','9961077889','Kottayam','Brass nilavilakku lamp (1)',1899,'UPI','delivered','2026-11-10','2026-11-13'),
 ('NK-10252','Sreekanth K','9847133221','Kochi','Coconut oil 1 L (2)',520,'COD','cancelled','2026-11-25',NULL);

-- the app's user: may READ orders and ADD returns. Nothing else.
GRANT CONNECT ON DATABASE nilakart TO support_app;
GRANT USAGE ON SCHEMA public TO support_app;
GRANT SELECT ON orders TO support_app;
GRANT SELECT, INSERT ON returns TO support_app;
GRANT USAGE ON SEQUENCE returns_return_id_seq TO support_app;
