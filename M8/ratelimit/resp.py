"""A minimal Redis client (the RESP protocol) so the course runs without extra packages.
In your own projects use redis-py: `pip install redis`, then redis.Redis.from_url(url).eval(...)."""
import socket
from urllib.parse import urlparse


class MiniRedis:
    def __init__(self, url="redis://localhost:6379/0", timeout=2.0):
        u = urlparse(url)
        self.sock = socket.create_connection((u.hostname or "localhost", u.port or 6379), timeout=timeout)
        self.f = self.sock.makefile("rb")
        if u.password:
            self.cmd("AUTH", u.password)

    def cmd(self, *args):
        out = b"*%d\r\n" % len(args)
        for a in args:
            a = str(a).encode()
            out += b"$%d\r\n%s\r\n" % (len(a), a)
        self.sock.sendall(out)
        return self._read()

    def _read(self):
        line = self.f.readline().rstrip(b"\r\n")
        kind, rest = line[:1], line[1:]
        if kind == b"+":
            return rest.decode()
        if kind == b"-":
            raise RuntimeError(rest.decode())
        if kind == b":":
            return int(rest)
        if kind == b"$":
            n = int(rest)
            if n < 0:
                return None
            data = self.f.read(n + 2)[:-2]
            return data.decode()
        if kind == b"*":
            return [self._read() for _ in range(int(rest))]
        raise RuntimeError(f"bad reply {line!r}")

    def eval(self, script, keys, args):
        return self.cmd("EVAL", script, len(keys), *keys, *args)

    def ping(self):
        return self.cmd("PING")
