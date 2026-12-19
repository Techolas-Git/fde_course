"""Exercise D3: this backend works on your laptop but the deployed frontend shows
"Failed to fetch" and the browser console says the request was blocked by CORS.
Find the problem and fix it so the allowed origin comes from an environment variable."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/todos")
def list_todos():
    return [{"id": 1, "title": "Deploy the to-do app", "done": False}]
