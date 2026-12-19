# F2.08 · a JWT is 3 parts joined by dots: header.payload.signature
# Parts 1 and 2 are only base64url-encoded, NOT encrypted: anyone can read them.
import base64
import json

import jwt   # PyJWT

token = open("sample_jwt.txt").read().strip()
header_b64, payload_b64, signature_b64 = token.split(".")


def b64url_decode(part: str) -> dict:
    part += "=" * (-len(part) % 4)            # add back the padding JWTs remove
    return json.loads(base64.urlsafe_b64decode(part))


print("header: ", b64url_decode(header_b64))
print("payload:", b64url_decode(payload_b64))
print("signature (first 12 chars):", signature_b64[:12], "...")

# Only the server that knows the secret can check the signature
data = jwt.decode(token, "week6-demo-secret-for-class-only-0001", algorithms=["HS256"], options={"verify_exp": False})
print("verified with the right secret:", data["name"])

try:
    jwt.decode(token, "a-different-secret-somebody-guessed-99", algorithms=["HS256"], options={"verify_exp": False})
except jwt.InvalidSignatureError as e:
    print("wrong secret ->", type(e).__name__)

# Change the payload (role: student -> admin) and keep the old signature
fake_payload = base64.urlsafe_b64encode(json.dumps(
    {"sub": "42", "name": "Anjali Nair", "role": "admin", "iat": 1795000000, "exp": 1795003600}
).encode()).decode().rstrip("=")
forged = ".".join([header_b64, fake_payload, signature_b64])
try:
    jwt.decode(forged, "week6-demo-secret-for-class-only-0001", algorithms=["HS256"], options={"verify_exp": False})
except jwt.InvalidSignatureError as e:
    print("edited payload ->", type(e).__name__)

try:
    jwt.decode(token, "week6-demo-secret-for-class-only-0001", algorithms=["HS256"])
except jwt.ExpiredSignatureError as e:
    print("checking expiry ->", type(e).__name__, "(exp was", data["exp"], ")")
