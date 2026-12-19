import time
from webhooks.signing import sign_lead, verify_lead, sign_slack, verify_slack


def test_lead_roundtrip():
    ts, sig = sign_lead("s", b"{}")
    assert verify_lead("s", b"{}", ts, sig) == (True, "ok")


def test_lead_tampered_and_old():
    ts, sig = sign_lead("s", b'{"a":1}')
    assert verify_lead("s", b'{"a":2}', ts, sig)[1] == "signature mismatch"
    ts, sig = sign_lead("s", b"{}", int(time.time()) - 400)
    assert verify_lead("s", b"{}", ts, sig)[1].startswith("timestamp too old")


def test_slack_known_vector():
    # Slack's documented example (api.slack.com/authentication/verifying-requests-from-slack)
    secret = "8f742231b10e8888abcd99yyyzzz85a5"
    body = (b"token=xyzz0WbapA4vBCDEFasx0q6G&team_id=T1DC2JH3J&team_domain=testteamnow&channel_id=G8PSS9T3V&"
            b"channel_name=foobar&user_id=U2CERLKJA&user_name=roadrunner&command=%2Fwebhook-collect&text=&"
            b"response_url=https%3A%2F%2Fhooks.slack.com%2Fcommands%2FT1DC2JH3J%2F397700885554%2F96rGlfmibIGlgcZRskXaIFfN&"
            b"trigger_id=398738663015.47445629121.803a0bc887a14d10d2c447fce8b6703c")
    ts = "1531420618"
    assert sign_slack(secret, body, ts)[1] == "v0=a2114d57b48eac39b9ad189dd8316235a7b4a8d21a10bd27519666489c69b503"
    assert verify_slack(secret, body, ts, "v0=a2114d57b48eac39b9ad189dd8316235a7b4a8d21a10bd27519666489c69b503", now=1531420618 + 10)[0]
