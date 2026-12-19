"""Rate limits (M8.05): a token bucket per user. Each request takes 1 token; tokens refill at a steady rate up to
a maximum (the burst). Empty bucket → 429 Too Many Requests with a Retry-After.

MemoryBucket: one process (a laptop, one replica). RedisBucket: shared by every replica (production scales to
several containers; a per-process limit would multiply by the number of replicas).
"""
import math
import time


class MemoryBucket:
    def __init__(self, capacity, per_minute, clock=time.monotonic):
        self.capacity, self.rate, self.clock = capacity, per_minute / 60.0, clock
        self.state = {}                                   # key -> (tokens, last)

    def take(self, key, cost=1):
        now = self.clock()
        tokens, last = self.state.get(key, (self.capacity, now))
        tokens = min(self.capacity, tokens + (now - last) * self.rate)
        if tokens >= cost:
            self.state[key] = (tokens - cost, now)
            return True, 0
        self.state[key] = (tokens, now)
        return False, math.ceil((cost - tokens) / self.rate)


LUA = """
local key, cap, rate, now, cost = KEYS[1], tonumber(ARGV[1]), tonumber(ARGV[2]), tonumber(ARGV[3]), tonumber(ARGV[4])
local s = redis.call('HMGET', key, 'tokens', 'last')
local tokens = tonumber(s[1]) or cap
local last = tonumber(s[2]) or now
tokens = math.min(cap, tokens + (now - last) * rate)
local ok = 0
if tokens >= cost then tokens = tokens - cost ok = 1 end
redis.call('HSET', key, 'tokens', tokens, 'last', now)
redis.call('EXPIRE', key, 3600)
if ok == 1 then return {1, 0} end
return {0, math.ceil((cost - tokens) / rate)}
"""


class RedisBucket:
    """The same rule, run INSIDE Redis as one Lua script, so two replicas can't both spend the last token."""

    def __init__(self, redis, capacity, per_minute, clock=time.time):
        self.r, self.capacity, self.rate, self.clock = redis, capacity, per_minute / 60.0, clock

    def take(self, key, cost=1):
        ok, wait = self.r.eval(LUA, [f"rl:{key}"], [self.capacity, self.rate, self.clock(), cost])
        return bool(int(ok)), int(wait)
