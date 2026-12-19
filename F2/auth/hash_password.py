# F2.08 · store passwords as slow, salted hashes with bcrypt. NEVER store the password itself.
import bcrypt

password = "Kochi@2026"

hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))
print(hashed.decode())                       # $2b$12$<22-char salt><31-char hash>

again = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))
print("same password, same hash?", hashed == again)   # False: a new salt every time

print("correct password:", bcrypt.checkpw(b"Kochi@2026", hashed))
print("wrong password:  ", bcrypt.checkpw(b"kochi@2026", hashed))
