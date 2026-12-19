"""Use a refresh token to get a new access token before the old one expires (Slack token rotation).

    python -m oauth.refresh            # refreshes if the token expires within 5 minutes
    python -m oauth.refresh --force
"""
import sys, time
import httpx
from common.env import load_env, need, mask
load_env()
import os
from oauth import token_store

API_BASE = os.environ.get("SLACK_API_BASE", "https://slack.com/api").rstrip("/")


def access_token(force=False, margin=int(os.environ.get("TOKEN_MARGIN", 300))):
    t = token_store.load()
    if not t:
        raise SystemExit("No tokens yet: run python -m oauth.slack_install")
    if not t.get("refresh_token"):
        return t["access_token"]  # rotation off: this token does not expire
    left = t["expires_at"] - time.time()
    if left > margin and not force:
        print(f"token still valid for {int(left)}s, no refresh needed")
        return t["access_token"]
    r = httpx.post(f"{API_BASE}/oauth.v2.access", data={"client_id": need("SLACK_CLIENT_ID"), "client_secret": need("SLACK_CLIENT_SECRET"),
                                                        "grant_type": "refresh_token", "refresh_token": t["refresh_token"]}).json()
    if not r.get("ok"):
        raise SystemExit(f"refresh failed: {r.get('error')} -> reinstall the app")
    token_store.save(r)
    print(f"refreshed: old {mask(t['access_token'])} -> new {mask(r['access_token'])}, expires in {r['expires_in']}s; new refresh token issued (old one is now dead)")
    return r["access_token"]


if __name__ == "__main__":
    access_token(force="--force" in sys.argv)
