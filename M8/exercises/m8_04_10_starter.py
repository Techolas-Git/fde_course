"""M8.04-M8.10 code exercises (E6-E10). Run: python3 exercises/m8_04_10_starter.py
Replace each `raise NotImplementedError` with your code. The checks at the bottom say PASS, FAIL or TODO."""


# E6 (M8.04) · What should the worker do with a failed job?
def next_step(error_kind, attempts, max_attempts=3, base=1.0, cap=60.0):
    """error_kind: 'transient' (busy, timeout) or 'permanent' (bad input). attempts: tries so far, including this one.
    Return ('retry', seconds_to_wait) or ('dead', None). Waits: base, 2*base, 4*base ... never above cap."""
    raise NotImplementedError("E6")


# E7 (M8.07) · Kubernetes or a managed container service?
def needs_kubernetes(case):
    """case: dict with services (int), platform_team (bool), existing_cluster (bool), gpu_scheduling (bool).
    Return 'kubernetes' when the client already runs a cluster, or needs GPU scheduling, or has a platform team
    AND 10+ services. Otherwise 'managed containers'."""
    raise NotImplementedError("E7")


# E8 (M8.08) · Gateway choices
def pick_deployment(order, health):
    """order: model groups in the order to try, e.g. ['hr-fast', 'hr-fast-backup'].
    health: {'hr-fast': 'down' | 'cooling' | 'ok', ...}. Return the first 'ok' group, or None."""
    raise NotImplementedError("E8")


def cache_scope(is_personal, user_id):
    """'shared' for answers that are the same for everyone; 'user:<id>' for anything personal."""
    raise NotImplementedError("E8")


# E9 (M8.09) · May this prompt version go to production?
def promote_ok(baseline, candidate):
    """baseline, candidate: dicts of eval metrics (higher is better), e.g. {'correct': 19, 'cited': 18}.
    Promote only if no metric in the baseline got worse. A metric missing from the candidate counts as worse."""
    raise NotImplementedError("E9")


# E10 (M8.10) · Two numbers for the client
def model_rupees(questions, tokens_in, tokens_out, price_in, price_out, cache_hit=0.0, rate=93):
    """Model cost a month in Rs, rounded to 2 decimals. Prices are US$ per 1M tokens; cached answers cost nothing."""
    raise NotImplementedError("E10")


def payback_months(setup_rs, saving_rs, running_rs):
    """Months to earn back the setup cost, 1 decimal. None if the monthly saving doesn't beat the running cost."""
    raise NotImplementedError("E10")


# ---------------- self-checks (don't edit) ----------------
def _check(name, fn):
    try:
        fn()
        print(f"{name}: PASS")
    except NotImplementedError:
        print(f"{name}: TODO")
    except AssertionError as e:
        print(f"{name}: FAIL {e}")


def _e6():
    assert next_step("transient", 1) == ("retry", 1.0), "first retry waits base"
    assert next_step("transient", 2) == ("retry", 2.0), "then doubles"
    assert next_step("transient", 3) == ("dead", None), "3 tries is the limit"
    assert next_step("permanent", 1) == ("dead", None), "bad input: don't retry"
    assert next_step("transient", 8, max_attempts=10, base=1, cap=60) == ("retry", 60), "capped"


def _e7():
    small = {"services": 3, "platform_team": False, "existing_cluster": False, "gpu_scheduling": False}
    assert needs_kubernetes(small) == "managed containers"
    assert needs_kubernetes({**small, "existing_cluster": True}) == "kubernetes"
    assert needs_kubernetes({**small, "services": 12}) == "managed containers", "many services, nobody to run it"
    assert needs_kubernetes({**small, "services": 12, "platform_team": True}) == "kubernetes"
    assert needs_kubernetes({**small, "gpu_scheduling": True}) == "kubernetes"


def _e8():
    order = ["hr-fast", "hr-fast-backup"]
    assert pick_deployment(order, {"hr-fast": "ok", "hr-fast-backup": "ok"}) == "hr-fast"
    assert pick_deployment(order, {"hr-fast": "cooling", "hr-fast-backup": "ok"}) == "hr-fast-backup"
    assert pick_deployment(order, {"hr-fast": "down", "hr-fast-backup": "down"}) is None
    assert pick_deployment(order, {"hr-fast-backup": "ok"}) == "hr-fast-backup", "unknown = not ok"
    assert cache_scope(False, "anu") == "shared" and cache_scope(True, "anu") == "user:anu"


def _e9():
    base = {"correct": 19, "cited": 18, "refused_right": 5}
    assert promote_ok(base, {"correct": 19, "cited": 18, "refused_right": 5})
    assert promote_ok(base, {"correct": 20, "cited": 18, "refused_right": 5})
    assert not promote_ok(base, {"correct": 25, "cited": 0, "refused_right": 6}), "better on one, worse on another"
    assert not promote_ok(base, {"correct": 19, "cited": 18}), "a missing metric counts as worse"


def _e10():
    assert model_rupees(4400, 370, 25, 0.10, 0.50, cache_hit=0.10) == 18.23
    assert model_rupees(0, 370, 25, 0.10, 0.50) == 0
    assert payback_months(150000, 16200, 742) == 9.7
    assert payback_months(150000, 700, 742) is None


if __name__ == "__main__":
    for n, f in [("E6", _e6), ("E7", _e7), ("E8", _e8), ("E9", _e9), ("E10", _e10)]:
        _check(n, f)
