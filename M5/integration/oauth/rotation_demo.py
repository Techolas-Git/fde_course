"""Watch a rotating Slack token expire and get refreshed (practice server: python mock/mock_server.py --rotate --ttl 3).

    python -m oauth.rotation_demo
"""
import os, time
import httpx
from common.env import load_env, mask
load_env()
from oauth import token_store
from oauth.refresh import access_token

API = os.environ.get("SLACK_API_BASE", "https://slack.com/api").rstrip("/")


def auth_test(tok):
    return httpx.post(f"{API}/auth.test", headers={"Authorization": f"Bearer {tok}"}).json()


if __name__ == "__main__":
    t = token_store.load()
    old = t["access_token"]
    print(f"1 access token {mask(old)} expires in {t['expires_in']}s; refresh token {mask(t['refresh_token'])}")
    print("2 auth.test now        ->", auth_test(old).get("ok"))
    time.sleep(t["expires_in"] + 1)
    r = auth_test(old)
    print("3 auth.test after expiry ->", r.get("ok"), r.get("error"))
    new = access_token(margin=0)
    print("4 auth.test new token  ->", auth_test(new).get("ok"))
    r = httpx.post(f"{API}/oauth.v2.access", data={"client_id": os.environ["SLACK_CLIENT_ID"], "client_secret": os.environ["SLACK_CLIENT_SECRET"],
                                                   "grant_type": "refresh_token", "refresh_token": t["refresh_token"]}).json()
    print("5 re-use the OLD refresh token ->", r.get("ok"), r.get("error"))
