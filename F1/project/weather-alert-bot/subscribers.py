"""Add, remove and list subscribers in PostgreSQL."""
import psycopg


def add_subscriber(conn, name, chat_id, city):
    """True if added, False if that chat id is already there. Hint: catch psycopg.errors.UniqueViolation,
    then conn.rollback()."""
    # TODO


def remove_subscriber(conn, chat_id):
    # TODO
    pass


def subscribers_by_city(conn):
    """{'Kochi': [(name, chat_id), ...], ...}: fetch each city's weather once, not once per person."""
    # TODO
