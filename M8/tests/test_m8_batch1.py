"""Tests for M8.01-M8.06: the app, config, auth, rate limits, secrets, the Dockerfile rules, the cost model."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["HR_APP_NO_AUTOLOAD"] = "1"
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from auth import api_keys, course_idp  # noqa: E402
from hr_assistant import config  # noqa: E402
from hr_assistant.app import create_app  # noqa: E402
from ratelimit.token_bucket import MemoryBucket  # noqa: E402


def dev_client(**env):
    return TestClient(create_app(config.load({"APP_ENV": "dev", **env})))


def ask(c, q, user="anu"):
    return c.post("/ask", json={"question": q}, headers={"x-dev-user": f"{user}@nilaveli.example"})


def test_answers_with_a_citation():
    r = ask(dev_client(), "How many casual leave days do I get in a year?")
    assert r.status_code == 200 and "12" in r.json()["answer"] and r.json()["sources"]


def test_permissions_inside_search():
    c = dev_client()
    assert "11.0 - 18.0" not in ask(c, "What is the salary band for L3?", "anu").json()["answer"]
    assert "11.0 - 18.0" in ask(c, "What is the salary band for L3?", "rahul").json()["answer"]


def test_refuses_when_nothing_found():
    assert ask(dev_client(), "Is there a gym membership benefit?").json()["refused"] is True


def test_prod_refuses_course_defaults():
    with pytest.raises(config.ConfigError):
        config.load({"APP_ENV": "prod"})
    ok = config.load({"APP_ENV": "prod", "MODEL_API_KEY": "x" * 20, "API_KEY_PEPPER": "y" * 32,
                      "MODEL_BASE_URL": "https://model.internal/v1"})
    assert ok.auth_mode == "course"


def test_describe_masks_secrets():
    d = config.describe(config.load({"MODEL_API_KEY": "sk-proj-not-a-real-verysecretvalue123"}))
    assert "verysecret" not in str(d)


def test_easyauth_refused_in_dev():
    with pytest.raises(config.ConfigError):
        create_app(config.load({"APP_ENV": "dev", "AUTH_MODE": "easyauth"}))


def test_course_auth_401_403_and_token():
    c = TestClient(create_app(config.load({"AUTH_MODE": "course"}), jwks_provider=course_idp.jwks))
    assert c.get("/whoami").status_code == 401
    tok = course_idp.issue_token("anu@nilaveli.example")
    assert c.get("/whoami", headers={"Authorization": f"Bearer {tok}"}).status_code == 200
    assert c.get("/whoami", headers={"Authorization": "Bearer " + course_idp.issue_token("x@gmail.example")}).status_code == 403
    expired = course_idp.issue_token("anu@nilaveli.example", now=1_700_000_000)
    assert c.get("/whoami", headers={"Authorization": f"Bearer {expired}"}).status_code == 401


def test_api_keys_hashed_and_revocable():
    store = {}
    key = api_keys.create("anu@nilaveli.example", store, "pepper")
    assert key not in str(store) and api_keys.check(key, store, "pepper") == "anu@nilaveli.example"
    assert api_keys.check(key, store, "other-pepper") is None
    api_keys.revoke(key.split("_")[1], store)
    assert api_keys.check(key, store, "pepper") is None


def test_rate_limit_429_with_retry_after():
    c = TestClient(create_app(config.load({}), bucket=MemoryBucket(2, 6)))
    codes = [ask(c, "How many casual leave days do I get?").status_code for _ in range(3)]
    assert codes == [200, 200, 429]
    assert "retry-after" in ask(c, "How many casual leave days?").headers


def test_health_and_ready():
    c = dev_client()
    assert c.get("/health").json() == {"status": "ok"} and c.get("/ready").status_code == 200


def test_secret_scan_finds_history_only_with_flag():
    d = tempfile.mkdtemp()
    subprocess.run([sys.executable, "security/make_leaky_repo.py", d], cwd=ROOT, check=True, capture_output=True)
    plain = subprocess.run([sys.executable, "security/secret_scan.py", d], cwd=ROOT, capture_output=True, text=True)
    hist = subprocess.run([sys.executable, "security/secret_scan.py", d, "--history"], cwd=ROOT, capture_output=True, text=True)
    assert plain.returncode == 0 and hist.returncode == 1 and "OpenAI key" in hist.stdout


def test_course_repo_is_clean():
    r = subprocess.run([sys.executable, "security/secret_scan.py", "."], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_dockerfile_rules():
    sys.path.insert(0, str(ROOT / "exercises" / "dockerfile_fix"))
    from check_dockerfile import check
    assert all(ok for _, ok in check((ROOT / "Dockerfile").read_text()))
    assert not any(ok for _, ok in check((ROOT / "exercises/dockerfile_fix/Dockerfile.bad").read_text()))


def test_cost_estimate_free_grant():
    sys.path.insert(0, str(ROOT / "deploy"))
    from cost_estimate import monthly
    assert monthly(100)["container_apps_rs"] == 0 and monthly(300, min_replicas=1)["container_apps_rs"] > 0


def test_model_server_openai_shape():
    from gateway.course_model_server import app
    c = TestClient(app)
    assert c.post("/v1/chat/completions", json={"model": "course-small", "messages": []}).status_code == 401
    r = c.post("/v1/chat/completions", headers={"Authorization": "Bearer course-key"},
               json={"model": "course-small", "messages": [{"role": "user", "content": "[1] T: Casual leave is 12 days.\n\nQuestion: casual leave days?"}]})
    assert r.status_code == 200 and r.json()["usage"]["total_tokens"] > 0 and "[1]" in r.json()["choices"][0]["message"]["content"]
