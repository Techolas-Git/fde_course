"""Talk to any OpenAI-compatible chat endpoint: the course model server now, the LiteLLM gateway in M8.08,
a real provider behind it later. The app never imports a provider SDK, so swapping models is a setting.

MODEL_BASE_URL=inprocess runs the course model in the same process (no server; for tests and first runs).
"""
import time

import httpx

from gateway import course_model


class ModelError(RuntimeError):
    pass


def chat(settings, messages, timeout=20.0):
    t0 = time.perf_counter()
    if settings.model_base_url == "inprocess":
        data = course_model.complete(settings.model_name, messages)
    else:
        try:
            r = httpx.post(settings.model_base_url.rstrip("/") + "/chat/completions",
                           headers={"Authorization": f"Bearer {settings.model_api_key}"},
                           json={"model": settings.model_name, "messages": messages, "temperature": 0},
                           timeout=timeout)
        except httpx.HTTPError as e:
            raise ModelError(f"model service unreachable: {type(e).__name__}") from None
        if r.status_code != 200:
            raise ModelError(f"model service returned {r.status_code}")
        data = r.json()
    return {"text": data["choices"][0]["message"]["content"], "usage": data.get("usage", {}),
            "model": data.get("model", settings.model_name), "ms": round((time.perf_counter() - t0) * 1000)}
