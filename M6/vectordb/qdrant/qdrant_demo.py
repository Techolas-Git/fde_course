"""M6.01: the HR chunks in Qdrant - a collection, points with payloads, and a payload filter.

Run:  python3 vectordb/qdrant/qdrant_demo.py
Uses the real qdrant-client if it is installed (in-memory mode, no server needed), otherwise the course stand-in.
Point it at a server with QDRANT_URL=http://localhost:6333 (and QDRANT_API_KEY for Qdrant Cloud).
"""
import os, sqlite3, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from ragkit.embed import CourseEmbedder

try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
    which = "qdrant-client"
except ImportError:
    sys.path.insert(0, os.path.dirname(__file__))
    from course_qdrant import QdrantClient, Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
    which = "course stand-in (pip install qdrant-client for the real one)"

emb = CourseEmbedder.load("models/course_embedder.pkl")
rows = sqlite3.connect("hr_demo/hr.db").execute("SELECT id, doc_id, page, section, text, embedding FROM chunks").fetchall()

url = os.environ.get("QDRANT_URL")
client = QdrantClient(url=url, api_key=os.environ.get("QDRANT_API_KEY")) if url else QdrantClient(":memory:")
print("client:", which, "| server:", url or "in memory")

# 1. a collection = one kind of thing with one vector size and one distance
client.create_collection("hr_policies", vectors_config=VectorParams(size=emb.dim, distance=Distance.COSINE))

# 2. points = id + vector + payload (any JSON: the metadata you filter on and cite)
topic = lambda doc: {"HR_Leave_Policy.pdf": "leave", "HR_Travel_Reimbursement_Policy.pdf": "travel"}.get(doc, "conduct")
client.upsert("hr_policies", points=[
    PointStruct(id=i, vector=np.frombuffer(e, np.float32).tolist(),
                payload={"doc": d, "page": p, "section": s, "topic": topic(d), "text": t})
    for i, d, p, s, t, e in rows])
print("points:", client.count("hr_policies").count)

# 3. search, then search again with a payload filter
qv = emb.embed(["What needs my manager's approval?"])[0].tolist()
print("\nQ: What needs my manager's approval?   (no filter)")
for h in client.query_points("hr_policies", query=qv, limit=3).points:
    print(f"   {h.score:.2f}  {h.payload['topic']:8s} p{h.payload['page']}  {h.payload['section'][:40]}")
print("\nsame question, filter topic = 'travel'")
f = Filter(must=[FieldCondition(key="topic", match=MatchValue(value="travel"))])
for h in client.query_points("hr_policies", query=qv, limit=3, query_filter=f).points:
    print(f"   {h.score:.2f}  {h.payload['topic']:8s} p{h.payload['page']}  {h.payload['section'][:40]}")
