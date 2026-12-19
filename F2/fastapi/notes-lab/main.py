# F2.06 LAB · hand-write a "notes" API. No AI tools for this one.
# Run:  uvicorn main:app --reload        Test:  pytest -q
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(title="Notes API")


class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=80)
    body: str = ""


class Note(NoteIn):
    id: int


notes: dict[int, Note] = {}
next_id = 1


# TODO 1: POST /notes  -> create a note, return it with status 201


# TODO 2: GET /notes/{note_id}  -> return the note, or 404 "Note not found"
