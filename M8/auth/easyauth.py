"""Azure Container Apps built-in authentication ("Easy Auth", M8.05 launch default).

The platform signs users in with Google (or Microsoft) BEFORE the request reaches your container, then adds
headers: X-MS-CLIENT-PRINCIPAL-NAME (the email) and X-MS-CLIENT-PRINCIPAL (base64 JSON with the claims).

Trust these headers ONLY when Easy Auth is switched on with 'Require authentication' and the container has no
other way in. On a laptop anyone can send them, so AUTH_MODE=easyauth refuses to run with APP_ENV=dev.
"""
import base64
import json


def principal(headers):
    name = headers.get("x-ms-client-principal-name")
    raw = headers.get("x-ms-client-principal")
    if not name or not raw:
        return None
    try:
        claims = json.loads(base64.b64decode(raw))
    except (ValueError, json.JSONDecodeError):
        return None
    return {"email": name.lower(), "provider": claims.get("auth_typ"), "claims": claims}
