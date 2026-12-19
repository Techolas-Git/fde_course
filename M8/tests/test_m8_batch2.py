"""M8.04-M8.10: queue, gateway, prompt registry, costs, IaC/K8s readers."""
import json
import os
import subprocess
import sys

import httpx
import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
os.environ["HR_APP_NO_AUTOLOAD"] = "1"

from costs import cost_model  # noqa: E402
from gateway.course_model import complete  # noqa: E402
from gateway.router import Gateway, GatewayError, cache_key, load_config  # noqa: E402
from jobs import jobq  # noqa: E402
from jobs.ingest import FlakyEmbedder, make_handler  # noqa: E402
from jobs.store import MemoryStore  # noqa: E402
from prompts.registry import Registry  # noqa: E402


class Clock:
    t = 1000.0

    def __call__(self):
        return self.t


# ---------- M8.04 queue ----------
def test_idempotent_enqueue():
    s = MemoryStore()
    a, new_a = jobq.enqueue(s, "ingest", {"file": "x"}, "x@1")
    b, new_b = jobq.enqueue(s, "ingest", {"file": "x"}, "x@1")
    c, _ = jobq.enqueue(s, "ingest", {"file": "x"}, "x@2")
    assert a == b and new_a and not new_b and c != a and jobq.counts(s)["ready"] == 2


def test_retry_then_done_and_poison_dead():
    clock = Clock()
    s = MemoryStore(clock)
    h = {"ingest": make_handler(FlakyEmbedder(fail_times=1))}
    ok, _ = jobq.enqueue(s, "ingest", {"file": "leave_policy_v3.2.md"}, now=clock())
    bad, _ = jobq.enqueue(s, "ingest", {"file": "nope.pdf"}, now=clock())
    assert jobq.work_once(s, h, now=clock())[1] == "retry in 1s"
    assert jobq.work_once(s, h, now=clock())[1] == "dead"                       # poison: no retry
    assert jobq.work_once(s, h, now=clock()) == (None, "idle")                  # the retry isn't due yet
    clock.t += 1
    assert jobq.work_once(s, h, now=clock()) == (ok, "done")
    assert jobq.status(s, bad)["status"] == "dead" and s.lrange(jobq.DEAD) == [bad]


def test_gives_up_after_max_attempts():
    clock = Clock()
    s = MemoryStore(clock)
    h = {"ingest": make_handler(FlakyEmbedder(down_for={"payroll_tax_faq.md"}))}
    j, _ = jobq.enqueue(s, "ingest", {"file": "payroll_tax_faq.md"}, now=clock())
    outcomes = []
    for _ in range(10):
        clock.t += 10
        jid, out = jobq.work_once(s, h, now=clock())
        if jid:
            outcomes.append(out)
    assert outcomes == ["retry in 1s", "retry in 2s", "dead"]
    assert "gave up after 3" in jobq.status(s, j)["error"]


def test_backoff_capped():
    assert [jobq.backoff(n, 1, 10) for n in (1, 2, 3, 4, 5)] == [1, 2, 4, 8, 10]


# ---------- M8.08 gateway ----------
def _provider(down):
    def handler(request):
        host = request.url.host + ":" + str(request.url.port)
        if host in down:
            raise httpx.ConnectError("down", request=request)
        body = json.loads(request.content)
        return httpx.Response(200, json=complete(body["model"], body["messages"]))
    return handler


@pytest.fixture
def gw(monkeypatch):
    monkeypatch.setenv("PROVIDER_A_URL", "http://a:1/v1")
    monkeypatch.setenv("PROVIDER_B_URL", "http://b:2/v1")
    down = set()
    clock = Clock()
    g = Gateway(load_config(), http=httpx.Client(transport=httpx.MockTransport(_provider(down))), clock=clock)
    return g, down, clock


MSG = [{"role": "user", "content": "Context:\n[1] Leave v1, s1: Casual leave is 12 days a year.\n\nQuestion: casual leave days?"}]


def test_gateway_fallback_and_cooldown(gw):
    g, down, clock = gw
    k = g.generate_key("app", 5)
    assert g.complete(k, "hr-fast", MSG)["_gateway"]["served_by"] == "hr-fast"
    down.add("a:1")
    out = g.complete(k, "hr-fast", MSG)["_gateway"]
    assert out["served_by"] == "hr-fast-backup" and out["fallback"] and len(out["tried"]) == 2
    assert g.complete(k, "hr-fast", MSG)["_gateway"]["tried"] == ["hr-fast: cooling down"]
    down.discard("a:1")
    clock.t += 31
    assert g.complete(k, "hr-fast", MSG)["_gateway"]["served_by"] == "hr-fast"
    down.update({"a:1", "b:2"})
    clock.t += 31
    with pytest.raises(GatewayError) as e:
        g.complete(k, "hr-fast", MSG)
    assert e.value.status == 503


def test_cache_only_within_scope(gw):
    g, _, _ = gw
    k = g.generate_key("app", 5)
    assert g.complete(k, "hr-fast", MSG)["_gateway"]["served_by"] == "hr-fast"          # no scope: no cache
    assert g.complete(k, "hr-fast", MSG)["_gateway"]["served_by"] == "hr-fast"
    g.complete(k, "hr-fast", MSG, cache_scope="user:anu")
    assert g.complete(k, "hr-fast", MSG, cache_scope="user:anu")["_gateway"]["served_by"] == "cache"
    assert g.complete(k, "hr-fast", MSG, cache_scope="user:rahul")["_gateway"]["served_by"] == "hr-fast"
    assert cache_key("m", MSG, "shared") != cache_key("m", MSG, "user:anu")


def test_keys_budget_and_models(gw):
    g, _, _ = gw
    tiny = g.generate_key("test", 0.0001, models=["hr-fast"])
    g.complete(tiny, "hr-fast", MSG)
    with pytest.raises(GatewayError) as e:
        g.complete(tiny, "hr-fast", MSG)
    assert e.value.status == 429
    with pytest.raises(GatewayError) as e:
        g.complete(tiny, "hr-smart", MSG)
    assert e.value.status == 403
    with pytest.raises(GatewayError) as e:
        g.complete(tiny[:-2] + "xx", "hr-fast", MSG)
    assert e.value.status == 401


def test_spend_line_has_tokens_and_rupees(gw):
    g, _, _ = gw
    line = g.complete(g.generate_key("app", 5), "hr-smart", MSG)["_gateway"]
    assert line["in"] > 0 and line["out"] > 0 and line["rupees"] > 0


# ---------- M8.09 prompts ----------
def test_course_model_follows_cite_rule():
    sysmsg = lambda t: [{"role": "system", "content": t}] + MSG
    assert "[1]" in complete("course-small", sysmsg("Cite every fact as [n]."))["choices"][0]["message"]["content"]
    assert "[1]" not in complete("course-small", sysmsg("Be friendly."))["choices"][0]["message"]["content"]


def test_registry_labels_rollback_and_cache(tmp_path):
    clock = Clock()
    r = Registry(tmp_path, cache_ttl=30, clock=clock)
    v1 = r.create_prompt("p", "Hello {{name}}", "first", "me", labels=["production"])
    v2 = r.create_prompt("p", "Hi {{name}}!", "second", "me", labels=["staging"])
    assert (v1, v2) == (1, 2) and r.get("p").version == 1 and r.get("p", label="staging").version == 2
    reader = Registry(tmp_path, cache_ttl=30, clock=clock)
    assert reader.get("p").version == 1
    r.set_label("p", "production", 2, "me", "promote")
    assert reader.get("p").version == 1                     # cached in the other process
    clock.t += 31
    assert reader.get("p").version == 2
    assert reader.get("p").compile(name="Anu") == "Hi Anu!"
    with pytest.raises(KeyError):
        reader.get("p").compile()
    with pytest.raises(ValueError):
        r.set_label("p", "production", 9, "me", "no such version")
    assert [e["event"] for e in r.history("p")] == ["create", "label", "create", "label", "label"]


def test_app_uses_labelled_prompt(tmp_path):
    from fastapi.testclient import TestClient
    from hr_assistant import config
    from hr_assistant.app import create_app
    r = Registry(tmp_path, cache_ttl=0)
    r.create_prompt("hr-answer", "Be friendly. Use the context.", "no cite", "me", labels=["production"])
    c = TestClient(create_app(config.load({"PROMPT_LABEL": "production"}), prompt_registry=r))
    out = c.post("/ask", json={"question": "How many casual leave days do I get in a year?"},
                 headers={"x-dev-user": "anu@nilaveli.example"}).json()
    assert out["prompt"] == "hr-answer v1" and "[1]" not in out["answer"] and "12" in out["answer"]


# ---------- M8.10 costs ----------
def test_cost_model_numbers():
    m = cost_model.monthly(cost_model.Customer("pilot", 400, tokens_in=370, tokens_out=25))
    assert m["questions"] == 4400 and m["total"] == 742 and cost_model.price_floor(m["total"]) == 1855
    assert cost_model.langfuse_rs(50_000) == 0 and cost_model.langfuse_rs(100_000) == 29 * 93
    assert cost_model.langfuse_rs(237_600) == (29 + 16) * 93
    assert cost_model.roi(600, 6, 450, 0.6, 742, 150000)["payback_months"] == 9.7


def test_cost_template_exists():
    assert os.path.exists(os.path.join(ROOT, "templates", "COST_MODEL.xlsx"))


# ---------- M8.07 readers ----------
def test_iac_and_k8s_readers():
    out = subprocess.run([sys.executable, "iac/read_tf.py", "iac"], cwd=ROOT, capture_output=True, text=True).stdout
    assert out.startswith("5 resources") and "stored in the state file" in out
    out = subprocess.run([sys.executable, "k8s/read_k8s.py", "k8s"], cwd=ROOT, capture_output=True, text=True).stdout
    assert "keep 2 copies" in out and "(cluster only)" in out and "WARNING" not in out
