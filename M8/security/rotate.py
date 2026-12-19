"""Rotate a key without downtime (M8.06): accept the OLD and the NEW key for a short overlap, move every client
to the new key, then revoke the old one. Course demo with an in-memory 'provider'.

    python3 security/rotate.py
"""
import secrets


class Provider:
    def __init__(self):
        self.valid = set()

    def create(self):
        k = "course-" + secrets.token_hex(8)
        self.valid.add(k)
        return k

    def revoke(self, k):
        self.valid.discard(k)


def demo():
    p = Provider()
    old = p.create()
    app_key, worker_key = old, old
    steps = [("start", None)]
    new = p.create()                                   # 1. create the new key (both valid now)
    steps.append(("new key created; both valid", None))
    app_key = new                                      # 2. update the secret store; restart the app
    steps.append(("app moved to the new key", None))
    worker_key = new                                   # 3. move every other client (workers, CI)
    steps.append(("worker moved", None))
    p.revoke(old)                                      # 4. revoke the old key
    steps.append(("old key revoked", None))
    for name, _ in steps:
        pass
    print("1. new key created while the old one still works")
    print(f"2. app uses new key:    {app_key in p.valid}")
    print(f"3. worker uses new key: {worker_key in p.valid}")
    print(f"4. old key revoked:     {old not in p.valid}  (a leaked copy is now useless)")
    print("Order matters: revoke first and every client breaks at once; never revoke and you're still exposed.")


if __name__ == "__main__":
    demo()
