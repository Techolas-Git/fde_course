"""Tracing for the HR assistant (M8.12). One request = one TRACE; each step inside it = an OBSERVATION
(a span for a step, a generation for a model call) with its time, input, output, tokens and rupees.

The API copies the Langfuse Python SDK (v5, checked 17 Dec 2026), so switching to the real thing is a setting:

    TRACING=off       (default) nothing is recorded, nothing slows down
    TRACING=jsonl     the COURSE TRACER: one JSON line per observation in TRACE_FILE (default traces/traces.jsonl)
    TRACING=langfuse  the real Langfuse SDK (pip install langfuse; LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY,
                      LANGFUSE_HOST). VERIFY the SDK version before class.

    from tracing import get_client, propagate_attributes
    lf = get_client()
    with lf.start_as_current_observation(as_type="span", name="ask", input={...}) as root:
        with propagate_attributes(user_id=uid, session_id=sid, tags=["hr"], metadata={"prompt": "v1"}):
            with lf.start_as_current_observation(as_type="generation", name="model", model="course-small") as g:
                g.update(output=text, usage_details={"input": 412, "output": 22}, cost_details={"total_rs": 0.01})

Rules (M8.12, M8.15): user ids are HASHED before they reach the tracer; every text field goes through mask()
(emails, phone numbers, 12-digit numbers, PAN) before it is written; secrets are never traced.
"""
import contextlib
import contextvars
import hashlib
import json
import os
import re
import threading
import time
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
_current = contextvars.ContextVar("current_observation", default=None)
_attrs = contextvars.ContextVar("trace_attributes", default={})

MASKS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)"), "[phone]"),
    (re.compile(r"(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)"), "[12-digit number]"),
    (re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), "[PAN]"),
]


def mask(value):
    """Blank out personal data before it is written anywhere: M8.15's pii.redact first (Aadhaar with its checksum,
    PAN, UPI, IFSC, account numbers, names), then the M8.12 patterns as a backstop for anything it misses."""
    if isinstance(value, str):
        try:
            from pii.redact import redact
            value = redact(value)
        except ImportError:                     # pii/ not copied into this image: the backstop still runs
            pass
        for rx, label in MASKS:
            value = rx.sub(label, value)
        return value
    if isinstance(value, dict):
        return {k: mask(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [mask(v) for v in value]
    return value


def hash_user(email, salt=None):
    """A stable pseudonym: the same person gets the same id, but the id doesn't reveal who they are.
    Keep the salt secret (TRACE_SALT), or anyone with a list of emails can rebuild the mapping."""
    salt = salt if salt is not None else os.environ.get("TRACE_SALT", "course-salt-change-me")
    return "u_" + hashlib.sha256((salt + (email or "").lower()).encode()).hexdigest()[:10]


class Observation:
    def __init__(self, tracer, as_type, name, parent, input=None, model=None, metadata=None):
        self.tracer, self.type, self.name, self.parent = tracer, as_type, name, parent
        self.id = tracer._new_id()
        self.trace_id = parent.trace_id if parent else tracer._new_id(trace=True)
        self.input, self.model = input, model
        self.output = None
        self.usage, self.cost, self.level, self.status_message = {}, {}, "DEFAULT", None
        self.metadata = dict(metadata or {})
        self.start_wall = tracer.now()
        self.t0 = tracer.clock()
        self.ms = None
        self.attrs = dict(_attrs.get())          # who/session/tags at the start

    def update(self, output=None, usage_details=None, cost_details=None, metadata=None, level=None,
               status_message=None, model=None, input=None):
        if output is not None:
            self.output = output
        if input is not None:
            self.input = input
        if usage_details:
            self.usage.update(usage_details)
        if cost_details:
            self.cost.update(cost_details)
        if metadata:
            self.metadata.update(metadata)
        if level:
            self.level = level
        if status_message:
            self.status_message = status_message
        if model:
            self.model = model
        return self

    def end(self):
        self.ms = round((self.tracer.clock() - self.t0) * 1000, 1)
        self.tracer._write(self)


class NoopTracer:
    """TRACING=off: the same calls, nothing recorded."""
    class _Obs:
        def update(self, **kw):
            return self

    @contextlib.contextmanager
    def start_as_current_observation(self, as_type="span", name="", **kw):
        yield self._Obs()

    def flush(self):
        pass


class CourseTracer:
    """Writes one JSON line per finished observation. Thread-safe; good enough for one app instance in class."""

    def __init__(self, path=None, clock=time.perf_counter, now=None, seed=None):
        self.path = path or os.environ.get("TRACE_FILE", "traces/traces.jsonl")
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        self.clock = clock
        self.now = now or (lambda: datetime.now(IST))
        self._lock = threading.Lock()
        self._seq = 0
        self._seed = seed

    def _new_id(self, trace=False):
        with self._lock:
            self._seq += 1
            n = self._seq
        if self._seed is not None:                         # repeatable ids for demos and tests
            return hashlib.sha256(f"{self._seed}-{n}".encode()).hexdigest()[: 12 if trace else 8]
        return os.urandom(6 if trace else 4).hex()

    @contextlib.contextmanager
    def start_as_current_observation(self, as_type="span", name="", input=None, model=None, metadata=None):
        parent = _current.get()
        obs = Observation(self, as_type, name, parent, input=input, model=model, metadata=metadata)
        token = _current.set(obs)
        try:
            yield obs
        except Exception as e:
            obs.update(level="ERROR", status_message=f"{type(e).__name__}: {e}")
            raise
        finally:
            _current.reset(token)
            obs.end()

    def _write(self, o):
        a = {**o.attrs, **{k: v for k, v in _attrs.get().items() if v}}
        rec = {"trace_id": o.trace_id, "id": o.id, "parent_id": o.parent.id if o.parent else None, "type": o.type,
               "name": o.name, "start": o.start_wall.isoformat(timespec="milliseconds"), "ms": o.ms,
               "input": mask(o.input), "output": mask(o.output), "model": o.model, "usage": o.usage, "cost": o.cost,
               "level": o.level, "status_message": mask(o.status_message), "metadata": mask(o.metadata),
               "user_id": a.get("user_id"), "session_id": a.get("session_id"), "tags": a.get("tags", [])}
        if a.get("metadata"):
            rec["metadata"] = {**mask(a["metadata"]), **rec["metadata"]}
        line = json.dumps(rec, ensure_ascii=False)
        with self._lock, open(self.path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def flush(self):
        pass                                               # every line is written when its observation ends


@contextlib.contextmanager
def propagate_attributes(user_id=None, session_id=None, tags=None, metadata=None):
    """Attach who/which session/tags to every observation created inside (same name as Langfuse's helper)."""
    cur = dict(_attrs.get())
    for k, v in (("user_id", user_id), ("session_id", session_id), ("tags", tags), ("metadata", metadata)):
        if v is not None:
            cur[k] = v
    token = _attrs.set(cur)
    try:
        yield
    finally:
        _attrs.reset(token)


_client = {"obj": None, "key": None}


def get_client():
    """The tracer chosen by TRACING. Created once per setting (like langfuse.get_client())."""
    mode = os.environ.get("TRACING", "off")
    key = (mode, os.environ.get("TRACE_FILE", ""))
    if _client["obj"] is not None and _client["key"] == key:
        return _client["obj"]
    if mode == "jsonl":
        obj = CourseTracer()
    elif mode == "langfuse":
        from langfuse import get_client as lf_get_client          # VERIFY: pip install langfuse (SDK v5)
        obj = lf_get_client()
    else:
        obj = NoopTracer()
    _client.update(obj=obj, key=key)
    return obj


def set_client(obj):
    """For demos and tests: use this tracer whatever TRACING says."""
    _client.update(obj=obj, key=(os.environ.get("TRACING", "off"), os.environ.get("TRACE_FILE", "")))
    return obj


def langfuse_propagate(**kw):
    """propagate_attributes for whichever tracer is active."""
    if os.environ.get("TRACING") == "langfuse":
        from langfuse import propagate_attributes as lf_prop       # VERIFY
        return lf_prop(**kw)
    return propagate_attributes(**kw)


def load(path):
    """Read a trace file back: {trace_id: [observations...]} in file order."""
    traces = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                traces.setdefault(r["trace_id"], []).append(r)
    return traces


def root_of(obs):
    return next(o for o in obs if o["parent_id"] is None)
