"""A tiny in-memory stand-in for qdrant-client, with the same names for the few calls we use.

Use the REAL client when you can:  pip install qdrant-client   (QdrantClient(":memory:") needs no server;
QdrantClient(url="http://localhost:6333") talks to a Qdrant server; Qdrant Cloud's free cluster works too).
This file exists so the M6.01 demo runs on a machine where pip is blocked. It does exact search, no HNSW.
"""
from dataclasses import dataclass, field
import numpy as np


class Distance:
    COSINE = "Cosine"
    DOT = "Dot"
    EUCLID = "Euclid"


@dataclass
class VectorParams:
    size: int
    distance: str = Distance.COSINE


@dataclass
class PointStruct:
    id: int
    vector: list
    payload: dict = field(default_factory=dict)


@dataclass
class MatchValue:
    value: object


@dataclass
class MatchAny:
    any: list


@dataclass
class FieldCondition:
    key: str
    match: object


@dataclass
class Filter:
    must: list = field(default_factory=list)
    must_not: list = field(default_factory=list)


@dataclass
class ScoredPoint:
    id: int
    score: float
    payload: dict


@dataclass
class QueryResponse:
    points: list


def _ok(cond, payload):
    v = payload.get(cond.key)
    if isinstance(cond.match, MatchValue):
        return v == cond.match.value
    if isinstance(cond.match, MatchAny):
        return v in cond.match.any
    return False


class QdrantClient:
    def __init__(self, location=":memory:", **kw):
        self.cols = {}

    def create_collection(self, collection_name, vectors_config):
        self.cols[collection_name] = {"cfg": vectors_config, "points": {}}

    def collection_exists(self, collection_name):
        return collection_name in self.cols

    def upsert(self, collection_name, points):
        col = self.cols[collection_name]
        for p in points:
            assert len(p.vector) == col["cfg"].size, f"vector has {len(p.vector)} numbers, collection expects {col['cfg'].size}"
            col["points"][p.id] = p          # same id again = replace (that's what "upsert" means)

    def count(self, collection_name):
        return type("C", (), {"count": len(self.cols[collection_name]["points"])})()

    def query_points(self, collection_name, query, limit=10, query_filter=None, with_payload=True):
        pts = list(self.cols[collection_name]["points"].values())
        if query_filter:
            pts = [p for p in pts if all(_ok(c, p.payload) for c in query_filter.must)
                   and not any(_ok(c, p.payload) for c in query_filter.must_not)]
        if not pts:
            return QueryResponse([])
        M = np.array([p.vector for p in pts], dtype=float)
        q = np.asarray(query, dtype=float)
        s = (M @ q) / (np.linalg.norm(M, axis=1) * np.linalg.norm(q))
        order = np.argsort(-s)[:limit]
        return QueryResponse([ScoredPoint(pts[i].id, float(s[i]), pts[i].payload) for i in order])

    def delete_collection(self, collection_name):
        self.cols.pop(collection_name, None)
