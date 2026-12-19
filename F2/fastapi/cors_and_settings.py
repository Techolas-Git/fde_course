# F2.06 · CORS + settings from .env + a PostgreSQL connection
import os

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()                                   # reads .env into os.environ
DATABASE_URL = os.environ["DATABASE_URL"]       # crash early if it's missing
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

app = FastAPI()

# Allow ONLY our React dev server, not "*"
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/db-check")
def db_check():
    with psycopg.connect(DATABASE_URL) as conn:
        row = conn.execute("SELECT version()").fetchone()
    return {"postgres": row[0].split(",")[0]}
