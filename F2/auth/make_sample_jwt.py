# Trainer script: makes the sample token in sample_jwt.txt (already done for you).
import jwt

payload = {"sub": "42", "name": "Anjali Nair", "role": "student", "iat": 1795000000, "exp": 1795003600}
token = jwt.encode(payload, "week6-demo-secret-for-class-only-0001", algorithm="HS256")
open("sample_jwt.txt", "w").write(token + "\n")
print(token)
