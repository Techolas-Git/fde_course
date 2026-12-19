"""Shared HMAC test cases (used for Ex 10 and its solution)."""
import hmac, hashlib

SECRET, TS, BODY = "test-secret", "1796200000", b'{"event_id":"evt_1","name":"Anjali Menon"}'
GOOD = "sha256=" + hmac.new(SECRET.encode(), TS.encode() + b"." + BODY, hashlib.sha256).hexdigest()


def run_cases(verify):
    assert verify(SECRET, BODY, TS, GOOD, now=1796200010) is True                        # good
    assert verify(SECRET, BODY + b" ", TS, GOOD, now=1796200010) is False                 # body changed by 1 byte
    assert verify("wrong-secret", BODY, TS, GOOD, now=1796200010) is False                # wrong secret
    assert verify(SECRET, BODY, TS, GOOD, now=1796200000 + 301) is False                  # too old
    assert verify(SECRET, BODY, None, GOOD, now=1796200010) is False                      # missing timestamp
    assert verify(SECRET, BODY, TS, "", now=1796200010) is False                          # missing signature
    assert verify(SECRET, BODY, "abc", GOOD, now=1796200010) is False                     # junk timestamp
