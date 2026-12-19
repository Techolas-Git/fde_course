"""Manage subscribers from the shell:
  python3 manage.py add "Anjali Menon" 123456789 Kochi
  python3 manage.py remove 123456789
  python3 manage.py list"""
import sys
from db import get_conn
from subscribers import add_subscriber, remove_subscriber, subscribers_by_city

with get_conn() as conn:
    conn.execute(open("schema.sql").read())
    conn.commit()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "add" and len(sys.argv) == 5:
        ok = add_subscriber(conn, sys.argv[2], int(sys.argv[3]), sys.argv[4])
        print("Added" if ok else "That chat id is already subscribed")
    elif cmd == "remove" and len(sys.argv) == 3:
        print("Removed" if remove_subscriber(conn, int(sys.argv[2])) else "No such chat id")
    elif cmd == "list":
        for city, people in subscribers_by_city(conn).items():
            print(f"{city}: " + ", ".join(n for n, _ in people))
    else:
        print(__doc__)
