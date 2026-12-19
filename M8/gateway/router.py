"""The course LLM gateway (M8.08): the ideas of LiteLLM's proxy, small enough to read in one sitting.

    one API for every model (OpenAI format)  ·  keys to the providers live only here
    retries and cooldowns per deployment      ·  fallbacks to another model group
    a response cache, with a rule about WHO may share a cached answer
    virtual keys with a rupee budget          ·  a spend log line for every call

It reads gateway/litellm_config.yaml (the same file the real LiteLLM proxy reads).
"""
import hashlib
import hmac
import json
import os
import secrets
import time

import httpx
import yaml

USD_TO_INR = 93.0


class GatewayError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def _env(v):
    return os.environ.get(v[len("os.environ/"):], "") if isinstance(v, str) and v.startswith("os.environ/") else v


def load_config(path=None):
    path = path or os.path.join(os.path.dirname(__file__), "litellm_config.yaml")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


class LocalCache:
    def __init__(self, ttl, clock=time.time):
        self.ttl, self.clock, self.d = ttl, clock, {}

    def get(self, k):
        v = self.d.get(k)
        return v[0] if v and v[1] > self.clock() else None

    def set(self, k, value):
        self.d[k] = (value, self.clock() + self.ttl)


class RedisCache:
    """Shared by every gateway replica. Uses the course RESP client; redis-py in your own projects."""
    def __init__(self, url, ttl):
        from ratelimit.resp import MiniRedis
        self.r, self.ttl = MiniRedis(url), ttl

    def get(self, k):
        v = self.r.cmd("GET", "gw:" + k)
        return json.loads(v) if v else None

    def set(self, k, value):
        self.r.cmd("SET", "gw:" + k, json.dumps(value), "EX", self.ttl)


def cache_key(model, messages, scope):
    """Same model + same messages + same scope = same key. The scope decides who may share an answer:
    'shared' for answers that are the same for everyone allowed to ask; 'user:<id>' for anything personal.
    No scope = don't cache at all."""
    body = json.dumps({"model": model, "messages": messages, "scope": scope}, sort_keys=True)
    return hashlib.sha256(body.encode()).hexdigest()


class Gateway:
    def __init__(self, config, http=None, clock=time.time, spend_path=None, cache=None):
        self.clock, self.http = clock, http or httpx.Client(timeout=config.get("router_settings", {}).get("timeout", 10))
        rs = config.get("router_settings", {})
        self.retries, self.allowed_fails = rs.get("num_retries", 0), rs.get("allowed_fails", 1)
        self.cooldown = rs.get("cooldown_time", 30)
        self.fallbacks = {k: v for d in rs.get("fallbacks", []) for k, v in d.items()}
        self.groups = {}
        for m in config["model_list"]:
            p = m["litellm_params"]
            self.groups.setdefault(m["model_name"], []).append({
                "name": m["model_name"], "model": p["model"].split("/", 1)[-1], "api_base": _env(p["api_base"]),
                "api_key": _env(p["api_key"]), "in": p.get("input_cost_per_token", 0),
                "out": p.get("output_cost_per_token", 0), "fails": 0, "cool_until": 0.0})
        ls = config.get("litellm_settings", {})
        cp = ls.get("cache_params", {})
        if cache is not None:
            self.cache = cache
        elif ls.get("cache"):
            self.cache = RedisCache(os.environ["REDIS_URL"], cp.get("ttl", 600)) if cp.get("type") == "redis" \
                else LocalCache(cp.get("ttl", 600), clock)
        else:
            self.cache = None
        self.master_key = _env(config.get("general_settings", {}).get("master_key", "")) or None
        self.keys = {}                      # key id -> {hash, alias, budget_rs, spent_rs, models}
        self.spend_path = spend_path

    # ---- virtual keys (LiteLLM: POST /key/generate, stored in its database) ----
    def generate_key(self, alias, max_budget_rs, models=None):
        kid, secret = secrets.token_hex(3), secrets.token_urlsafe(18)
        self.keys[kid] = {"hash": hashlib.sha256(secret.encode()).hexdigest(), "alias": alias,
                          "budget_rs": float(max_budget_rs), "spent_rs": 0.0, "models": models}
        return f"sk-gw-{kid}-{secret}"

    def check_key(self, key):
        try:
            _, _, kid, secret = key.split("-", 3)
            rec = self.keys[kid]
        except (ValueError, KeyError):
            raise GatewayError(401, "invalid gateway key") from None
        if not hmac.compare_digest(rec["hash"], hashlib.sha256(secret.encode()).hexdigest()):
            raise GatewayError(401, "invalid gateway key")
        return kid, rec

    # ---- the call ----
    def _call(self, dep, messages):
        r = self.http.post(dep["api_base"].rstrip("/") + "/chat/completions", json={"model": dep["model"],
                           "messages": messages, "temperature": 0}, headers={"Authorization": f"Bearer {dep['api_key']}"})
        if r.status_code == 429 or r.status_code >= 500:
            raise httpx.HTTPStatusError(f"{r.status_code}", request=r.request, response=r)
        if r.status_code != 200:
            raise GatewayError(502, f"provider refused the call ({r.status_code})")
        return r.json()

    def _try_group(self, group, messages, tried):
        for dep in self.groups.get(group, []):
            if dep["cool_until"] > self.clock():
                tried.append(f"{group}: cooling down")
                continue
            for attempt in range(1 + self.retries):
                try:
                    data = self._call(dep, messages)
                    dep["fails"] = 0
                    return dep, data
                except (httpx.HTTPError, httpx.HTTPStatusError) as e:
                    msg = f"HTTP {e.response.status_code}" if isinstance(e, httpx.HTTPStatusError) else type(e).__name__
                    tried.append(f"{group} try {attempt + 1}: {msg}")
                    dep["fails"] += 1
            if dep["fails"] >= self.allowed_fails:
                dep["cool_until"] = self.clock() + self.cooldown
        return None, None

    def complete(self, key, model, messages, cache_scope=None):
        kid, rec = self.check_key(key)
        if rec["models"] and model not in rec["models"]:
            raise GatewayError(403, f"key '{rec['alias']}' may not use {model}")
        if rec["spent_rs"] >= rec["budget_rs"]:
            raise GatewayError(429, f"budget exceeded for key '{rec['alias']}' (Rs {rec['budget_rs']:g})")
        if model not in self.groups:
            raise GatewayError(404, f"no model group {model}")
        t0 = time.perf_counter()
        ck = cache_key(model, messages, cache_scope) if (self.cache and cache_scope) else None
        if ck and (hit := self.cache.get(ck)):
            return self._log(kid, rec, model, None, hit, t0, cache_hit=True, tried=[])
        tried = []
        for group in [model] + self.fallbacks.get(model, []):
            dep, data = self._try_group(group, messages, tried)
            if dep:
                if ck:
                    self.cache.set(ck, data)
                return self._log(kid, rec, model, dep, data, t0, cache_hit=False, tried=tried)
        raise GatewayError(503, "all deployments failed: " + "; ".join(tried))

    def _log(self, kid, rec, model, dep, data, t0, cache_hit, tried):
        u = data.get("usage", {})
        rs = 0.0 if cache_hit else (u.get("prompt_tokens", 0) * dep["in"] + u.get("completion_tokens", 0) * dep["out"]) * USD_TO_INR
        rec["spent_rs"] += rs
        line = {"ts": round(self.clock(), 3), "key": rec["alias"], "requested": model,
                "served_by": "cache" if cache_hit else dep["name"], "fallback": bool(dep and dep["name"] != model),
                "tokens": u.get("total_tokens", 0), "in": u.get("prompt_tokens", 0), "out": u.get("completion_tokens", 0),
                "rupees": round(rs, 6), "ms": round((time.perf_counter() - t0) * 1000, 1),
                "tried": tried}
        if self.spend_path:
            with open(self.spend_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(line) + "\n")
        out = dict(data)
        out["model"] = model
        out["_gateway"] = line
        return out
