"""M6.03 demo: the ingestion pipeline is safe to re-run.

  run 1: a new folder          -> everything is ingested
  run 2: nothing changed       -> everything is skipped (no embedding cost)
  run 3: one policy changed    -> only that file is re-processed; its old chunks are replaced
  run 4: one file deleted      -> its chunks are removed
Run:  python3 pipeline/rerun_demo.py
"""
import os, shutil, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from ragkit import pipeline
from ragkit.store import SQLiteStore
from ragkit.embed import CourseEmbedder
import make_course_docs as M

tmp = tempfile.mkdtemp()
for f in os.listdir("data/hr_policies"):
    shutil.copy(os.path.join("data/hr_policies", f), tmp)
emb = CourseEmbedder.load("models/course_embedder.pkl")
store = SQLiteStore()
quiet = lambda *a: None


def run(label):
    print(f"\n-- {label}")
    st = pipeline.ingest_folder(tmp, store, emb, log=lambda m: print(m) if "OCR" not in m else None)
    print(f"   {st}  chunks in store: {store.count_chunks()}")


def metro_da():
    rows = store.db.execute("SELECT text FROM chunks WHERE text LIKE '%Metro:%'").fetchall()
    return [t[t.index("Metro:"):t.index("Metro:") + 75] for (t,) in rows]


run("run 1: new folder")
run("run 2: nothing changed")
print("   Metro allowance in the store:", metro_da())
M.travel_policy(os.path.join(tmp, "HR_Travel_Reimbursement_Policy.pdf"), metro_da="Rs 2,800")   # HR updates one rate
run("run 3: the travel policy changed (Metro DA Rs 2,500 -> Rs 2,800)")
print("   Metro allowance in the store:", metro_da())
os.remove(os.path.join(tmp, "HR_WFH_and_Conduct_Policy.pdf"))
run("run 4: the WFH policy was withdrawn (file deleted)")
shutil.rmtree(tmp)
