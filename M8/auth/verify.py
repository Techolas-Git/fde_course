"""Check an ID token from the identity provider. Every check matters:

  signature (RS256, the IdP's public key)  → nobody edited it
  issuer                                    → it came from OUR identity provider
  audience                                  → it was made for THIS app, not another one
  expiry                                    → it isn't an old stolen token
Never accept alg=none or HS256 when you expect RS256 (a classic attack).
"""
import jwt
from jwt import PyJWK


class AuthError(Exception):
    pass


def verify(token, jwks, issuer, audience, leeway=30):
    try:
        header = jwt.get_unverified_header(token)
        key = next((k for k in jwks["keys"] if k["kid"] == header.get("kid")), None)
        if key is None:
            raise AuthError("unknown signing key")
        return jwt.decode(token, PyJWK(key).key, algorithms=["RS256"], issuer=issuer, audience=audience, leeway=leeway)
    except jwt.ExpiredSignatureError:
        raise AuthError("token expired") from None
    except jwt.InvalidAudienceError:
        raise AuthError("token is for another app") from None
    except jwt.InvalidIssuerError:
        raise AuthError("token from an unknown issuer") from None
    except jwt.PyJWTError as e:
        raise AuthError(f"invalid token ({type(e).__name__})") from None
