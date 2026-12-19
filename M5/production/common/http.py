"""A tiny JSON-over-HTTP client built on the standard library (no installs needed).

    from common.http import call, HttpError
    data = call("POST", "http://127.0.0.1:8021/crm/v3/objects/contacts/search", {"phone": "+919847012345"},
                headers={"Authorization": "Bearer pat-course-valid"}, timeout=3)

Every non-2xx answer raises HttpError (with .status, .body and .retry_after).
A slow server raises TimeoutError; a server that isn't running raises ConnectionError.
"""
import json
import socket
import urllib.error
import urllib.request


class HttpError(Exception):
    def __init__(self, status, body, retry_after=None):
        self.status = status
        self.body = body
        self.retry_after = retry_after
        super().__init__(f"HTTP {status}: {body}")


def call(method, url, body=None, headers=None, timeout=5):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode() or "{}"
        try:
            parsed = json.loads(raw)
        except ValueError:
            parsed = {"raw": raw}
        ra = e.headers.get("Retry-After")
        raise HttpError(e.code, parsed, float(ra) if ra else None) from None
    except (socket.timeout, TimeoutError):
        raise TimeoutError(f"{method} {url} took longer than {timeout}s") from None
    except urllib.error.URLError as e:
        if isinstance(e.reason, (socket.timeout, TimeoutError)):
            raise TimeoutError(f"{method} {url} took longer than {timeout}s") from None
        raise ConnectionError(f"{method} {url}: {e.reason}") from None
