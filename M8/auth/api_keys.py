"""API keys for machine clients (a partner's script, a cron job). Store only a HASH: if the database leaks, the
keys don't. The key shows once, at creation, like GitHub and every provider.

Format: hrk_<8-char id>_<secret>.  The id finds the row; the secret is checked with HMAC-SHA256 + a server-side
pepper (an env secret), compared in constant time.
"""
import hashlib
import hmac
import secrets


def _hash(secret, pepper):
    return hmac.new(pepper.encode(), secret.encode(), hashlib.sha256).hexdigest()


def create(owner, store, pepper):
    kid, secret = secrets.token_hex(4), secrets.token_urlsafe(24)
    store[kid] = {"owner": owner, "hash": _hash(secret, pepper), "revoked": False}
    return f"hrk_{kid}_{secret}"                                  # show once; never store this string


def check(key, store, pepper):
    try:
        prefix, kid, secret = key.split("_", 2)
    except (ValueError, AttributeError):
        return None
    row = store.get(kid)
    if prefix != "hrk" or not row or row["revoked"]:
        return None
    return row["owner"] if hmac.compare_digest(row["hash"], _hash(secret, pepper)) else None


def revoke(kid, store):
    if kid in store:
        store[kid]["revoked"] = True
