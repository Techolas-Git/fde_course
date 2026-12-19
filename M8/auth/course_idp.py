"""A tiny OpenID Connect identity provider for class (offline). It does what Google or Microsoft sign-in does,
in about 100 lines, so you can see every step:

  1. the app sends the browser to /authorize with a PKCE code_challenge
  2. the user signs in; the IdP redirects back with a one-time code
  3. the app swaps code + code_verifier at /token for a signed ID token (RS256, 15 minutes)
  4. the app checks the token's signature with the IdP's public key (/jwks.json), issuer, audience and expiry

    uvicorn auth.course_idp:app --port 8200
Never use this outside class: real launches use the platform's sign-in (Azure Container Apps built-in
authentication with Google, M8.05).
"""
import base64
import hashlib
import json
import secrets
import time

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import RedirectResponse

from auth.users import PASSWORDS, USERS

ISSUER = "http://localhost:8200"
_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
KID = "course-key-1"
_CODES = {}                    # code -> (email, client_id, redirect_uri, code_challenge, expires)
CLIENTS = {"hr-assistant": {"redirect_uris": ["http://localhost:8000/auth/callback"]}}

app = FastAPI(title="Course identity provider (OIDC, class only)")


def jwks():
    pub = _KEY.public_key().public_numbers()
    b64 = lambda n: base64.urlsafe_b64encode(n.to_bytes((n.bit_length() + 7) // 8, "big")).rstrip(b"=").decode()
    return {"keys": [{"kty": "RSA", "kid": KID, "use": "sig", "alg": "RS256", "n": b64(pub.n), "e": b64(pub.e)}]}


def issue_token(email, audience="hr-assistant", lifetime=900, now=None):
    now = int(now or time.time())
    claims = {"iss": ISSUER, "sub": hashlib.sha256(email.encode()).hexdigest()[:16], "email": email, "aud": audience,
              "iat": now, "exp": now + lifetime}
    return jwt.encode(claims, _KEY, algorithm="RS256", headers={"kid": KID})


@app.get("/.well-known/openid-configuration")
def discovery():
    return {"issuer": ISSUER, "authorization_endpoint": ISSUER + "/authorize", "token_endpoint": ISSUER + "/token",
            "jwks_uri": ISSUER + "/jwks.json", "id_token_signing_alg_values_supported": ["RS256"],
            "code_challenge_methods_supported": ["S256"]}


@app.get("/jwks.json")
def jwks_endpoint():
    return jwks()


@app.post("/authorize")
def authorize(email: str = Form(...), password: str = Form(...), client_id: str = Form(...),
              redirect_uri: str = Form(...), code_challenge: str = Form(...), state: str = Form(...)):
    client = CLIENTS.get(client_id)
    if not client or redirect_uri not in client["redirect_uris"]:
        raise HTTPException(400, "unknown client or redirect_uri")       # stops tokens being sent to an attacker
    if email not in USERS or not secrets.compare_digest(PASSWORDS[email], password):
        raise HTTPException(401, "wrong email or password")
    code = secrets.token_urlsafe(24)
    _CODES[code] = (email, client_id, redirect_uri, code_challenge, time.time() + 60)
    return RedirectResponse(f"{redirect_uri}?code={code}&state={state}", status_code=303)


@app.post("/token")
def token(code: str = Form(...), code_verifier: str = Form(...), client_id: str = Form(...),
          redirect_uri: str = Form(...)):
    item = _CODES.pop(code, None)                                         # one-time: a replayed code fails
    if not item:
        raise HTTPException(400, "invalid or used code")
    email, cid, ruri, challenge, expires = item
    if time.time() > expires or cid != client_id or ruri != redirect_uri:
        raise HTTPException(400, "expired code or wrong client")
    s256 = base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode()).digest()).rstrip(b"=").decode()
    if not secrets.compare_digest(s256, challenge):
        raise HTTPException(400, "PKCE check failed")                     # a stolen code is useless without the verifier
    return {"id_token": issue_token(email), "token_type": "Bearer", "expires_in": 900}
