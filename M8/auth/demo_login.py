"""The whole sign-in, step by step, offline (M8.05): course identity provider + the HR assistant in AUTH_MODE=course.

    python3 auth/demo_login.py
"""
import base64
import hashlib
import os
import secrets
import sys
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["HR_APP_NO_AUTOLOAD"] = "1"
from fastapi.testclient import TestClient  # noqa: E402

from auth import course_idp  # noqa: E402
from hr_assistant import config  # noqa: E402
from hr_assistant.app import create_app  # noqa: E402

idp = TestClient(course_idp.app)
s = config.load({"APP_ENV": "dev", "AUTH_MODE": "course"})
app = TestClient(create_app(s, jwks_provider=course_idp.jwks))
REDIRECT = "http://localhost:8000/auth/callback"


def sign_in(email, password="course-password"):
    verifier = secrets.token_urlsafe(48)                                    # stays in the app
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    r = idp.post("/authorize", data={"email": email, "password": password, "client_id": "hr-assistant",
                                     "redirect_uri": REDIRECT, "code_challenge": challenge, "state": "xyz"},
                 follow_redirects=False)
    if r.status_code != 303:
        return None, f"sign-in refused ({r.status_code}: {r.json()['detail']})"
    code = parse_qs(urlparse(r.headers["location"]).query)["code"][0]
    t = idp.post("/token", data={"code": code, "code_verifier": verifier, "client_id": "hr-assistant",
                                 "redirect_uri": REDIRECT})
    return t.json()["id_token"], code


if __name__ == "__main__":
    print("1. No token                  ->", app.get("/whoami").status_code, "(401: who are you?)")
    tok, code = sign_in("anu@nilaveli.example")
    print("2. Anu signs in (PKCE)       -> ID token", tok[:24] + "…")
    print("3. /whoami with the token    ->", app.get("/whoami", headers={"Authorization": f"Bearer {tok}"}).json())
    q = {"question": "What is the salary band for L3?"}
    print("4. Anu asks about salaries   ->", app.post("/ask", json=q, headers={"Authorization": f"Bearer {tok}"}).json()["answer"])
    rt, _ = sign_in("rahul@nilaveli.example")
    print("5. Rahul (manager), same Q   ->", app.post("/ask", json=q, headers={"Authorization": f"Bearer {rt}"}).json()["answer"])
    reused = idp.post("/token", data={"code": code, "code_verifier": "x", "client_id": "hr-assistant", "redirect_uri": REDIRECT})
    print("6. Replay Anu's used code    ->", reused.status_code, reused.json()["detail"])
    print("7. Wrong password            ->", sign_in("anu@nilaveli.example", "guess")[1])
    old = course_idp.issue_token("anu@nilaveli.example", now=1_700_000_000)
    print("8. An expired token          ->", app.get("/whoami", headers={"Authorization": f"Bearer {old}"}).json()["detail"])
    other = course_idp.issue_token("anu@nilaveli.example", audience="payroll-app")
    print("9. A token for another app   ->", app.get("/whoami", headers={"Authorization": f"Bearer {other}"}).json()["detail"])
    h, p, sig = tok.split(".")
    pad = lambda x: x + "=" * (-len(x) % 4)
    claims = base64.urlsafe_b64decode(pad(p)).decode().replace("anu@", "meera@")
    forged = ".".join([h, base64.urlsafe_b64encode(claims.encode()).rstrip(b"=").decode(), sig])
    print("10. Edit the email to Meera  ->", app.get("/whoami", headers={"Authorization": f"Bearer {forged}"}).json()["detail"])
    stranger = course_idp.issue_token("visitor@gmail.example")
    print("11. Signed in, not staff     ->", app.get("/whoami", headers={"Authorization": f"Bearer {stranger}"}).status_code, "(403: we know who you are; you may not)")
