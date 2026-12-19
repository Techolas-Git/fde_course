"""Settings come from environment variables, never from code (M8.06).

APP_ENV=dev   : course defaults so everything runs offline on a laptop.
APP_ENV=prod  : the app REFUSES TO START if a secret is missing or still a course default. Fail at start, not at
                the first user's request.
"""
import os
from dataclasses import dataclass

COURSE_DEFAULTS = {"API_KEY_PEPPER": "course-pepper-change-me", "MODEL_API_KEY": "course-key"}


class ConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    app_env: str
    model_base_url: str          # an OpenAI-compatible endpoint: the course model server, later the LiteLLM gateway
    model_name: str
    model_api_key: str
    auth_mode: str               # course | easyauth | apikey | none (dev only)
    idp_issuer: str              # the course identity provider (M8.05)
    idp_audience: str
    api_key_pepper: str
    rate_per_minute: int
    daily_rupee_cap: float
    redis_url: str
    log_questions: bool          # store question TEXT? Off by default (M8.15 will redact)
    prompt_label: str = ""       # M8.09: '' = the built-in prompt; 'production' = whatever the registry labels so
    prompt_dir: str = ""         # where the prompt registry lives ('' = prompts/store in the repo)
    guardrails: bool = False     # M8.14: input/context/output checks (guardrails/checks.py); prod requires them

    @property
    def is_prod(self):
        return self.app_env == "prod"


def load(env=None):
    e = dict(os.environ if env is None else env)
    s = Settings(
        app_env=e.get("APP_ENV", "dev"),
        model_base_url=e.get("MODEL_BASE_URL", "inprocess"),
        model_name=e.get("MODEL_NAME", "course-small"),
        model_api_key=e.get("MODEL_API_KEY", COURSE_DEFAULTS["MODEL_API_KEY"]),
        auth_mode=e.get("AUTH_MODE", "none" if e.get("APP_ENV", "dev") == "dev" else "course"),
        idp_issuer=e.get("IDP_ISSUER", "http://localhost:8200"),
        idp_audience=e.get("IDP_AUDIENCE", "hr-assistant"),
        api_key_pepper=e.get("API_KEY_PEPPER", COURSE_DEFAULTS["API_KEY_PEPPER"]),
        rate_per_minute=int(e.get("RATE_PER_MINUTE", "20")),
        daily_rupee_cap=float(e.get("DAILY_RUPEE_CAP", "5")),
        redis_url=e.get("REDIS_URL", ""),
        log_questions=e.get("LOG_QUESTIONS", "0") == "1",
        prompt_label=e.get("PROMPT_LABEL", ""),
        prompt_dir=e.get("PROMPT_DIR", ""),
        guardrails=e.get("GUARDRAILS", "1" if e.get("APP_ENV", "dev") == "prod" else "0") == "1",
    )
    if s.is_prod:
        problems = []
        if s.auth_mode == "none":
            problems.append("AUTH_MODE=none is not allowed in prod")
        for name, default in COURSE_DEFAULTS.items():
            if e.get(name, default) == default:
                problems.append(f"{name} is missing or still the course default")
        if not s.guardrails:
            problems.append("GUARDRAILS=0 is not allowed in prod")
        if s.model_base_url == "inprocess":
            problems.append("MODEL_BASE_URL must point at a model service in prod")
        if problems:
            raise ConfigError("refusing to start: " + "; ".join(problems))
    return s


def describe(s):
    """What the app prints at start: every setting, secrets masked (never log a secret)."""
    out = {}
    for k, v in s.__dict__.items():
        if k in ("model_api_key", "api_key_pepper"):
            v = (v[:4] + "…" + f"({len(v)} chars)") if v else "(empty)"
        out[k] = v
    return out
