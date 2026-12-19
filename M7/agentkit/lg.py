"""LangGraph's shape, small enough to read in one sitting (M7.01–M7.02).

    from agentkit.lg import StateGraph, START, END, MemorySaver, PgSaver

Same names and calls as real LangGraph (v1: StateGraph, add_node, add_edge, add_conditional_edges, compile,
invoke, stream, get_state, get_state_history; a checkpointer per thread_id), so the course graphs run on either:

    USE_LANGGRAPH=1  -> this module re-exports the real `langgraph` classes (pip install langgraph; VERIFY)
    otherwise        -> the course stand-in below (offline, no install)

What the stand-in does NOT do (real LangGraph does): parallel branches in one step, Send, sub-graph streaming,
async. Human approval (M7.08) works like real LangGraph: a node calls interrupt(payload); the run stops and
invoke() returns the state with "__interrupt__"; invoke(Command(resume=value), same thread) re-runs that node
from the top and interrupt() returns the value this time.
"""
import copy
import json
import os
import typing

START, END = "__start__", "__end__"

class GraphCrash(RuntimeError):
    pass


class Interrupt(typing.NamedTuple):
    value: object
    node: str = ""


class Command(typing.NamedTuple):
    """invoke(Command(resume=value), config) continues a paused run; interrupt() returns `value`."""
    resume: object = None


class _Paused(Exception):
    def __init__(self, value):
        self.value = value


_RESUME = {}          # thread -> the value waiting for interrupt()
_CURRENT = {"thread": None}


def interrupt(value):
    """Pause the run here and show `value` to a person. On resume, returns what they answered."""
    t = _CURRENT["thread"]
    if t in _RESUME:
        return _RESUME.pop(t)
    raise _Paused(value)


def _reducers(schema):
    """Keys declared as Annotated[list, operator.add] are ADDED to, not replaced (LangGraph's reducers)."""
    out = {}
    try:
        hints = typing.get_type_hints(schema, include_extras=True)
    except Exception:
        return out
    for k, t in hints.items():
        for meta in getattr(t, "__metadata__", ()):
            if callable(meta):
                out[k] = meta
    return out


class MemorySaver:  # noqa: F811
    """Keeps every checkpoint in memory: lost when the program stops (fine for tests and demos)."""

    def __init__(self):
        self.rows = {}

    def put(self, thread, cp):
        self.rows.setdefault(thread, []).append(copy.deepcopy(cp))

    def list(self, thread):
        return copy.deepcopy(self.rows.get(thread, []))


class PgSaver:
    """Checkpoints in PostgreSQL: they survive a crash or a restart (the course's stand-in for PostgresSaver)."""

    def __init__(self, dsn=""):
        import psycopg
        self.conn = psycopg.connect(dsn or os.getenv("DATABASE_URL", ""), autocommit=True)
        self.conn.execute("""CREATE TABLE IF NOT EXISTS course_checkpoints (
            thread_id text, step int, node text, state jsonb, next jsonb, created_at timestamptz DEFAULT now(),
            PRIMARY KEY (thread_id, step))""")

    def put(self, thread, cp):
        self.conn.execute("INSERT INTO course_checkpoints (thread_id, step, node, state, next) VALUES (%s,%s,%s,%s,%s) "
                          "ON CONFLICT (thread_id, step) DO UPDATE SET node=EXCLUDED.node, state=EXCLUDED.state, next=EXCLUDED.next",
                          (thread, cp["step"], cp["node"], json.dumps(cp["state"]), json.dumps(cp["next"])))

    def list(self, thread):
        rows = self.conn.execute("SELECT step, node, state, next FROM course_checkpoints WHERE thread_id=%s ORDER BY step", (thread,)).fetchall()
        return [{"step": s, "node": n, "state": st, "next": nx} for s, n, st, nx in rows]

    def delete(self, thread):
        self.conn.execute("DELETE FROM course_checkpoints WHERE thread_id=%s", (thread,))


class Snapshot(typing.NamedTuple):
    values: dict
    next: tuple
    step: int
    node: str


class StateGraph:  # noqa: F811
    def __init__(self, state_schema=dict):
        self.schema, self.nodes, self.edges, self.cond = state_schema, {}, {}, {}

    def add_node(self, name, fn):
        self.nodes[name] = fn
        return self

    def add_edge(self, a, b):
        self.edges.setdefault(a, []).append(b)
        return self

    def set_entry_point(self, name):
        return self.add_edge(START, name)

    def add_conditional_edges(self, source, router, path_map=None):
        self.cond[source] = (router, path_map)
        return self

    def compile(self, checkpointer=None):
        for a, bs in self.edges.items():
            for b in [a] + bs:
                if b not in self.nodes and b not in (START, END):
                    raise ValueError(f"edge uses unknown node {b!r}")
        return CompiledGraph(self, checkpointer)


class CompiledGraph:
    def __init__(self, g, saver):
        self.g, self.saver, self.red = g, saver, _reducers(g.schema)

    # ---- one step ----
    def _merge(self, state, update):
        new = dict(state)
        for k, v in (update or {}).items():
            new[k] = self.red[k](new.get(k, type(v)()), v) if k in self.red else v
        return new

    def _next(self, node, state):
        if node in self.g.cond:
            router, pm = self.g.cond[node]
            r = router(state)
            r = r if isinstance(r, list) else [r]
            return [pm[x] if pm else x for x in r]
        return list(self.g.edges.get(node, [END]))

    # ---- running ----
    def _thread(self, config):
        c = (config or {}).get("configurable", {})
        return c.get("thread_id", "default"), c.get("checkpoint_id")

    def stream(self, inp, config=None, crash_at=None, max_steps=50):
        """Yields {node: update} after each node, like stream_mode="updates". inp=None resumes the thread."""
        thread, from_cp = self._thread(config)
        history = self.saver.list(thread) if self.saver else []
        self._paused = None
        if isinstance(inp, Command):
            _RESUME[thread] = inp.resume
            inp = None
        if inp is None:
            if not history:
                raise ValueError(f"nothing to resume for thread {thread!r}")
            base = history[-1] if from_cp is None else next(h for h in history if h["step"] == int(from_cp))
            state, todo, step = base["state"], list(base["next"]), base["step"]
        else:
            state, todo, step = self._merge({}, inp), self._next(START, {}) if START in self.g.cond else list(self.g.edges[START]), 0
        while todo:
            node = todo.pop(0)
            if node == END:
                continue
            step += 1
            if step > max_steps:
                raise GraphCrash(f"recursion limit {max_steps} reached")
            if crash_at and step == crash_at:
                raise GraphCrash(f"crashed during step {step} ({node})")
            _CURRENT["thread"] = thread
            try:
                update = self.g.nodes[node](state)
            except _Paused as p:
                step -= 1                                   # the node did not finish: it runs again on resume
                if self.saver:
                    self.saver.put(thread, {"step": step, "node": f"{node} (waiting)", "state": state,
                                            "next": [node] + [t for t in todo if t != END]})
                self._paused = Interrupt(p.value, node)
                self._last = state
                return
            finally:
                _CURRENT["thread"] = None
            state = self._merge(state, update)
            todo = self._next(node, state) + todo
            if self.saver:
                self.saver.put(thread, {"step": step, "node": node, "state": state, "next": [t for t in todo if t != END]})
            yield {node: update}
        self._last = state

    def invoke(self, inp, config=None, **kw):
        for _ in self.stream(inp, config, **kw):
            pass
        if self._paused:
            return {**self._last, "__interrupt__": [self._paused]}
        return self._last

    def get_state(self, config):
        h = self.saver.list(self._thread(config)[0])
        last = h[-1]
        return Snapshot(last["state"], tuple(last["next"]), last["step"], last["node"])

    def get_state_history(self, config):
        return [Snapshot(h["state"], tuple(h["next"]), h["step"], h["node"]) for h in reversed(self.saver.list(self._thread(config)[0]))]

    def draw_ascii(self):
        lines = []
        for a in [START] + list(self.g.nodes):
            if a in self.g.cond:
                _, pm = self.g.cond[a]
                lines.append(f"{a} --?--> " + " | ".join(sorted(set(pm.values()) if pm else ["(router)"])))
            for b in self.g.edges.get(a, []):
                lines.append(f"{a} -----> {b}")
        return "\n".join(lines)


# Real LangGraph replaces the stand-in when asked (placed LAST so these names win). PgSaver stays the course's:
# with real LangGraph use langgraph.checkpoint.postgres.PostgresSaver (pip install langgraph-checkpoint-postgres).
if os.getenv("USE_LANGGRAPH") == "1":                           # pragma: no cover - VERIFY on a lab PC
    from langgraph.graph import StateGraph, START, END          # noqa: F401,F811,E402
    from langgraph.checkpoint.memory import InMemorySaver as MemorySaver   # noqa: F401,F811,E402
    from langgraph.types import interrupt, Command, Interrupt   # noqa: F401,F811,E402
