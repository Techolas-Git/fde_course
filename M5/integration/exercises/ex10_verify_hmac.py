"""Ex 10 · Verify an HMAC signature: accept a good request, reject a bad one.   pytest tests/test_ex10.py
Format: X-Lead-Signature: sha256=<hex HMAC-SHA256(secret, f"{timestamp}.{raw body}")>, reject if older than 300 s."""
import hmac, hashlib, time


def verify(secret: str, body: bytes, timestamp: str, signature: str, now: float = None) -> bool:
    # TODO: 1) missing values -> False  2) too old -> False  3) compute expected  4) compare with hmac.compare_digest
    raise NotImplementedError
