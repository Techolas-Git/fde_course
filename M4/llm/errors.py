"""Our own error types, so the app never has to know each SDK's error names."""


class LLMError(Exception):
    """Something went wrong talking to a model."""


class RateLimited(LLMError):
    """HTTP 429: too many requests (or tokens) per minute. Wait, then retry."""
    def __init__(self, msg="rate limited (429)", retry_after=None):
        super().__init__(msg)
        self.retry_after = retry_after  # seconds, if the server told us


class Overloaded(LLMError):
    """HTTP 500/503/529: the provider is busy. Safe to retry after a wait."""


class TimedOut(LLMError):
    """No answer within our time limit."""


class BadRequest(LLMError):
    """HTTP 400/401/403/404: our mistake (bad key, wrong model name...). Retrying won't help."""


RETRYABLE = (RateLimited, Overloaded, TimedOut)


def translate(exc: Exception) -> Exception:
    """Map any SDK's exception to one of ours by its HTTP status code or class name."""
    if isinstance(exc, LLMError):
        return exc
    status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
    name = type(exc).__name__.lower()
    if status == 429 or "ratelimit" in name or "resourceexhausted" in name:
        ra = None
        resp = getattr(exc, "response", None)
        if resp is not None and getattr(resp, "headers", None):
            try:
                ra = float(resp.headers.get("retry-after"))
            except (TypeError, ValueError):
                ra = None
        return RateLimited(str(exc), retry_after=ra)
    if "timeout" in name:
        return TimedOut(str(exc))
    if status in (500, 502, 503, 504, 529) or "overloaded" in name or "unavailable" in name:
        return Overloaded(str(exc))
    if status in (400, 401, 403, 404):
        return BadRequest(str(exc))
    return LLMError(f"{type(exc).__name__}: {exc}")
