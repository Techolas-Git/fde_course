"""Run: uvicorn app:app --reload   then open http://127.0.0.1:8000/docs"""
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from model import predict_price, INFO

app = FastAPI(title="Used-car price predictor (dealer)")


class CarIn(BaseModel):
    brand: str
    model: str
    year: int = Field(ge=2005, le=2026)
    # TODO: km_driven (0 to 5 lakh km), fuel, transmission, owner (use Literal[...] for fixed choices), city


@app.get("/health")
def health():
    return {"status": "ok", "model": INFO["model"]}


# TODO: POST /predict that takes a CarIn, returns predict_price(...),
#       and answers 400 with a clear message for a brand the model has never seen.
