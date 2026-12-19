"""Ready-made to-do backend for the F2.05 lab.

F2.05: you only RUN this and connect your React to-do app to it.
F2.06–F2.08: you write your own FastAPI backend to replace it.

Start it:  ./run.sh      (or: uvicorn main:app --reload --port 8000)
Try it:    http://localhost:8000/docs

Data lives in memory: restarting the server resets the list.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="To-do backend (F2.05)")

# CORS: which websites may call this API from a browser.
# ⚠ F2.05 lab: something on this line stops your React app from calling the API.
#   Find it with the browser's Console and Network tabs before you change anything.
ALLOWED_ORIGINS = ["http://localhost:5174"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TodoIn(BaseModel):
    title: str


class TodoUpdate(BaseModel):
    title: str
    done: bool


todos = [
    {"id": 1, "title": "Buy rice and coconut", "done": False},
    {"id": 2, "title": "Pay KSEB electricity bill", "done": True},
    {"id": 3, "title": "Finish F2 exercises", "done": False},
]
next_id = 4


def find(todo_id: int):
    for t in todos:
        if t["id"] == todo_id:
            return t
    raise HTTPException(status_code=404, detail=f"No to-do with id {todo_id}")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/todos")
def list_todos():
    return todos


@app.post("/todos", status_code=201)
def add_todo(item: TodoIn):
    global next_id
    title = item.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    todo = {"id": next_id, "title": title, "done": False}
    next_id += 1
    todos.append(todo)
    return todo


@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, item: TodoUpdate):
    todo = find(todo_id)
    todo["title"] = item.title
    todo["done"] = item.done
    return todo


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    todo = find(todo_id)
    todos.remove(todo)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
