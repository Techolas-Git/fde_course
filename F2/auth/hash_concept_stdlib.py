# F2.08 · the same idea with Python's built-in scrypt (a slow hash), so you can see
# salt + slow hash + compare without installing anything. Use bcrypt or argon2 in real apps.
import hashlib
import hmac
import os
import time


def hash_password(password: str) -> str:
    salt = os.urandom(16)                                   # random salt per user
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + "$" + digest.hex()


def check_password(password: str, stored: str) -> bool:
    salt_hex, digest_hex = stored.split("$")
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
    return hmac.compare_digest(digest.hex(), digest_hex)   # constant-time compare


stored = hash_password("Kochi@2026")
print("stored:", stored[:20] + "..." + stored[-12:])
print("same password twice gives the same text?", hash_password("Kochi@2026") == stored)
print("correct:", check_password("Kochi@2026", stored))
print("wrong:  ", check_password("kochi@2026", stored))

start = time.perf_counter()
for _ in range(10):
    check_password("guess", stored)
print(f"10 guesses took {time.perf_counter() - start:.2f} s  <- slow on purpose")
fast = time.perf_counter()
for _ in range(10):
    hashlib.sha256(b"guess").hexdigest()
print(f"10 plain SHA-256 hashes took {time.perf_counter() - fast:.6f} s  <- far too fast for passwords")
