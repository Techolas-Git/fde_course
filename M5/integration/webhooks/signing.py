"""HMAC signatures: prove a webhook really came from the sender who knows the shared secret.

Two formats used in M5:
  * our lead webhook:  X-Lead-Signature: sha256=<hex of HMAC-SHA256(secret, f"{timestamp}.{body}")>
  * Slack requests:    X-Slack-Signature: v0=<hex of HMAC-SHA256(signing_secret, f"v0:{timestamp}:{body}")>
Both also send a timestamp; we reject anything older than 5 minutes (stops replays of old requests).
"""
import hmac, hashlib, time

TOLERANCE = 300  # seconds


def _hex(secret, msg: bytes):
    return hmac.new(secret.encode(), msg, hashlib.sha256).hexdigest()


def sign_lead(secret, body: bytes, ts=None):
    ts = str(ts or int(time.time()))
    return ts, "sha256=" + _hex(secret, ts.encode() + b"." + body)


def verify_lead(secret, body: bytes, ts, signature, now=None):
    return _verify(secret, ts.encode() + b"." + body if ts else b"", ts, signature, "sha256=", now)


def sign_slack(secret, body: bytes, ts=None):
    ts = str(ts or int(time.time()))
    return ts, "v0=" + _hex(secret, b"v0:" + ts.encode() + b":" + body)


def verify_slack(secret, body: bytes, ts, signature, now=None):
    return _verify(secret, b"v0:" + (ts or "").encode() + b":" + body, ts, signature, "v0=", now)


def _verify(secret, msg, ts, signature, prefix, now):
    """Return (ok, reason)."""
    if not ts or not signature:
        return False, "missing timestamp or signature"
    try:
        age = abs((now or time.time()) - int(ts))
    except ValueError:
        return False, "bad timestamp"
    if age > TOLERANCE:
        return False, f"timestamp too old ({int(age)}s)"
    expected = prefix + _hex(secret, msg)
    if not hmac.compare_digest(expected, signature):  # constant-time compare: never use ==
        return False, "signature mismatch"
    return True, "ok"
