"""Where the queue keeps its state. Two stores with the same methods:

MemoryStore  one process, for tests and first runs (like fakeredis).
RedisStore   a real Redis server, so the web app and any number of workers share one queue.

Only Redis commands that every Redis-compatible server has are used (Redis 7/8, Valkey).
In your own projects use redis-py (`pip install redis`) or a library such as RQ; this file shows what they do.
"""
import time

from ratelimit.resp import MiniRedis


class MemoryStore:
    def __init__(self, clock=time.time):
        self.clock, self.kv, self.lists, self.hashes, self.zsets = clock, {}, {}, {}, {}

    def set_nx(self, key, value, ttl):
        exp = self.kv.get(key, (None, 0))[1]
        if key in self.kv and exp > self.clock():
            return False
        self.kv[key] = (value, self.clock() + ttl)
        return True

    def get(self, key):
        v = self.kv.get(key)
        return v[0] if v and v[1] > self.clock() else None

    def lpush(self, key, value):
        self.lists.setdefault(key, []).insert(0, value)

    def rpop(self, key):
        lst = self.lists.get(key) or []
        return lst.pop() if lst else None

    def lrange(self, key):
        return list(self.lists.get(key, []))

    def llen(self, key):
        return len(self.lists.get(key, []))

    def hset(self, key, mapping):
        self.hashes.setdefault(key, {}).update({k: str(v) for k, v in mapping.items()})

    def hgetall(self, key):
        return dict(self.hashes.get(key, {}))

    def zadd(self, key, score, member):
        self.zsets.setdefault(key, {})[member] = score

    def zpop_due(self, key, now):
        z = self.zsets.get(key, {})
        due = sorted((s, m) for m, s in z.items() if s <= now)
        for _, m in due:
            del z[m]
        return [m for _, m in due]

    def zcard(self, key):
        return len(self.zsets.get(key, {}))


class RedisStore:
    def __init__(self, url):
        self.r = MiniRedis(url)

    def set_nx(self, key, value, ttl):
        return self.r.cmd("SET", key, value, "NX", "EX", int(ttl)) == "OK"

    def get(self, key):
        return self.r.cmd("GET", key)

    def lpush(self, key, value):
        self.r.cmd("LPUSH", key, value)

    def rpop(self, key):
        return self.r.cmd("RPOP", key)

    def lrange(self, key):
        return self.r.cmd("LRANGE", key, 0, -1)

    def llen(self, key):
        return self.r.cmd("LLEN", key)

    def hset(self, key, mapping):
        args = [x for kv in mapping.items() for x in kv]
        self.r.cmd("HSET", key, *args)

    def hgetall(self, key):
        flat = self.r.cmd("HGETALL", key) or []
        return dict(zip(flat[::2], flat[1::2]))

    def zadd(self, key, score, member):
        self.r.cmd("ZADD", key, score, member)

    def zpop_due(self, key, now):
        # a Lua script makes "read the due jobs and remove them" one step, so two workers never take the same job
        script = ("local m = redis.call('ZRANGEBYSCORE', KEYS[1], '-inf', ARGV[1]) "
                  "for _, x in ipairs(m) do redis.call('ZREM', KEYS[1], x) end return m")
        return self.r.eval(script, [key], [now]) or []

    def zcard(self, key):
        return self.r.cmd("ZCARD", key)
