"""What does a small app cost per month on Azure Container Apps (consumption plan)? M8.02.

Prices: US$, pay as you go, Central US as published (checked 17 Dec 2026); your region and currency may differ:
check the Azure pricing calculator for Central India. Course rate Rs 93 per US$. Model calls are NOT included
(that's the gateway's spend log, M8.08-M8.10).
"""
RS = 93
P = {"vcpu_active": 0.000024, "vcpu_idle": 0.000003, "mem": 0.000003, "req_per_million": 0.40,
     "acr_basic_day": 0.167}
FREE = {"vcpu_s": 180_000, "mem_s": 360_000, "requests": 2_000_000}


def monthly(requests_per_day, seconds_busy_per_request=1.0, vcpu=0.5, mem_gib=1.0, min_replicas=0,
            idle_tail_s=300, days=30, registry=True):
    """min_replicas=0: a replica runs only when there are requests, then stays ~5 min before scaling to zero.
    Rough model: each 'visit' (cluster of requests) keeps a replica for idle_tail_s; we assume 1 visit per 5
    requests. min_replicas=1: one replica all month (idle price when not busy)."""
    reqs = requests_per_day * days
    busy_s = reqs * seconds_busy_per_request
    if min_replicas == 0:
        idle_s = (reqs / 5) * idle_tail_s
    else:
        idle_s = max(0.0, min_replicas * days * 86400 - busy_s)
    vcpu_active = max(0.0, busy_s * vcpu - FREE["vcpu_s"])
    free_left = max(0.0, FREE["vcpu_s"] - busy_s * vcpu)
    vcpu_idle = max(0.0, idle_s * vcpu - free_left)
    mem = max(0.0, (busy_s + idle_s) * mem_gib - FREE["mem_s"])
    req = max(0, reqs - FREE["requests"]) / 1e6 * P["req_per_million"]
    usd = vcpu_active * P["vcpu_active"] + vcpu_idle * P["vcpu_idle"] + mem * P["mem"] + req
    acr = P["acr_basic_day"] * days if registry else 0.0
    return {"container_apps_rs": round(usd * RS), "registry_rs": round(acr * RS), "total_rs": round((usd + acr) * RS)}


if __name__ == "__main__":
    rows = [("class demo, scale to zero", dict(requests_per_day=100)),
            ("launch: 10 users x 30 questions/day", dict(requests_per_day=300)),
            ("busy: 5,000 questions/day", dict(requests_per_day=5000)),
            ("always on (min 1 replica), 300/day", dict(requests_per_day=300, min_replicas=1)),
            ("always on, 2 replicas, 1 vCPU / 2 GiB", dict(requests_per_day=300, min_replicas=2, vcpu=1, mem_gib=2))]
    print(f"{'scenario':<40}{'Container Apps':>16}{'Registry':>10}{'Total/month':>13}")
    for name, kw in rows:
        r = monthly(**kw)
        print(f"{name:<40}{'Rs ' + format(r['container_apps_rs'], ','):>16}{'Rs ' + format(r['registry_rs'], ','):>10}"
              f"{'Rs ' + format(r['total_rs'], ','):>13}")
    print("\nThe free grant covers small apps; the registry (~Rs 466/month) is often the biggest line.")
    print("Always-on replicas cost money every second. Model calls are extra (M8.10).")
