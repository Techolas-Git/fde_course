"""M8.01-M8.06 code exercises (E2-E5; E1 is exercises/dockerfile_fix). Run: python3 exercises/m8_01_06_starter.py
Each function has a TODO. The self-checks at the bottom say PASS or what's wrong."""
import re


# E2 (M8.06) · Spot a secret in a line of text.
def looks_like_secret(line):
    """Return True if the line contains an OpenAI-style key (sk- or sk-proj- then 20+ letters, digits, _ or -),
    an AWS access key id (AKIA + 16 capital letters or digits) or a private key header ('-----BEGIN ... PRIVATE KEY-----').
    Course placeholders that contain 'example' or 'change-me' are NOT secrets."""
    raise NotImplementedError("E2")


# E3 (M8.05) · A token bucket.
class Bucket:
    """capacity tokens to start; refills at per_second tokens per second, never above capacity.
    take(now) uses 1 token and returns True, or returns False and uses nothing. `now` is in seconds."""

    def __init__(self, capacity, per_second):
        raise NotImplementedError("E3")

    def take(self, now):
        raise NotImplementedError("E3")


# E4 (M8.05) · The right status code.
def status_for(signed_in, known_user, allowed, over_limit):
    """Return the HTTP status code for a request, checking in this order:
    not signed in → 401 · signed in but not a known user, or known but not allowed → 403 ·
    over the rate limit → 429 · otherwise 200."""
    raise NotImplementedError("E4")


# E5 (M8.02) · A monthly cost in rupees.
def monthly_rupees(vcpu_seconds, gib_seconds, requests, rate=93):
    """Azure Container Apps consumption plan, simplified: the first 180,000 vCPU-s, 360,000 GiB-s and 2,000,000
    requests a month are free; then US$0.000024 per vCPU-s, US$0.000003 per GiB-s and US$0.40 per million
    requests. Return the total in rupees (US$ × rate), rounded to a whole rupee."""
    raise NotImplementedError("E5")


# ---------------- self-checks (don't edit) ----------------
def _check(name, fn):
    try:
        fn()
        print(f"{name}: PASS")
    except NotImplementedError:
        print(f"{name}: TODO")
    except AssertionError as e:
        print(f"{name}: FAIL {e}")


def _e2():
    assert looks_like_secret('OPENAI_API_KEY="sk-proj-Ab12Cd34Ef56Gh78Ij90Kl"'), "OpenAI key"
    assert looks_like_secret("aws_key = AKIAIOSFODNN7EXAMPL3"), "AWS key id"
    assert looks_like_secret("-----BEGIN RSA PRIVATE KEY-----"), "private key"
    assert not looks_like_secret("MODEL_API_KEY=change-me-sk-proj-00000000000000000000"), "placeholder"
    assert not looks_like_secret("import os  # read the key from the environment"), "plain code"


def _e3():
    b = Bucket(3, 0.5)
    assert [b.take(0) for _ in range(4)] == [True, True, True, False], "burst of 3"
    assert b.take(1) is False and b.take(2.1) is True, "refill 1 token every 2 s"
    assert [b.take(100) for _ in range(4)] == [True, True, True, False], "never above capacity"


def _e4():
    assert status_for(False, False, False, False) == 401
    assert status_for(True, False, False, False) == 403
    assert status_for(True, True, False, False) == 403
    assert status_for(True, True, True, True) == 429
    assert status_for(True, True, True, False) == 200


def _e5():
    assert monthly_rupees(100_000, 200_000, 9_000) == 0, "inside the free grant"
    assert monthly_rupees(1_000_000, 2_000_000, 3_000_000) == 2325, "820k vCPU-s + 1.64M GiB-s + 1M requests = US$25.00"


if __name__ == "__main__":
    for n, f in [("E2", _e2), ("E3", _e3), ("E4", _e4), ("E5", _e5)]:
        _check(n, f)
