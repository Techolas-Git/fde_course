"""RateHistory, F1.16 version: the same methods as F1.11, but rows live in PostgreSQL, not a JSON file."""
from decimal import Decimal


class RateHistory:
    def __init__(self, conn, currency="INR"):
        self.conn = conn
        self.currency = currency

    def add(self, rate, when=None):
        """Save one rate. `when` is optional (the database fills in now())."""
        if rate <= 0:
            raise ValueError("rate must be positive")
        with self.conn.cursor() as cur:
            if when is None:
                cur.execute("INSERT INTO rates (currency, rate) VALUES (%s, %s)", (self.currency, rate))
            else:
                cur.execute("INSERT INTO rates (currency, rate, fetched_at) VALUES (%s, %s, %s)",
                            (self.currency, rate, when))
        self.conn.commit()

    def latest(self):
        """The newest rate as a Decimal, or None if there are no rows yet."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT rate FROM rates WHERE currency = %s ORDER BY fetched_at DESC, id DESC LIMIT 1",
                        (self.currency,))
            row = cur.fetchone()
        return row[0] if row else None

    def last(self, n=5):
        """The newest n rows as (rate, fetched_at) tuples, newest first."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT rate, fetched_at FROM rates WHERE currency = %s "
                        "ORDER BY fetched_at DESC, id DESC LIMIT %s", (self.currency, n))
            return cur.fetchall()

    def above(self, threshold):
        """How many saved rates were above the threshold."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM rates WHERE currency = %s AND rate > %s",
                        (self.currency, Decimal(str(threshold))))
            return cur.fetchone()[0]

    def average(self, n=7):
        """Average of the newest n rates, rounded to 2 places (the F1.14 PR feature)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT ROUND(AVG(rate), 2) FROM (SELECT rate FROM rates WHERE currency = %s "
                        "ORDER BY fetched_at DESC, id DESC LIMIT %s) AS recent", (self.currency, n))
            return cur.fetchone()[0]
