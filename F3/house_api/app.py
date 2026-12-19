"""F3.24 demo, step 2: serve the house price model through FastAPI.
Run:   uvicorn app:app --reload        then open http://127.0.0.1:8000/docs"""
from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel, Field
from model import predict_price, INFO

app = FastAPI(title="Kochi house price predictor")

Locality = Literal["Aluva", "Edappally", "Kakkanad", "Kalamassery", "Kaloor", "Palarivattom",
                   "Panampilly Nagar", "Thrikkakara", "Tripunithura", "Vyttila"]


class HouseIn(BaseModel):
    """What the client must send. Pydantic rejects anything else with a 422 error."""
    area_sqft: float = Field(gt=300, lt=10000, description="Built-up area in square feet")
    bedrooms: int = Field(ge=1, le=8)
    bathrooms: int = Field(ge=1, le=8)
    age_years: int = Field(ge=0, le=60)
    distance_to_city_km: float = Field(ge=0, le=60)
    locality: Locality
    furnishing: Literal["Furnished", "Semi-furnished", "Unfurnished", "Unknown"] = "Unknown"


@app.get("/health")
def health():
    return {"status": "ok", "model": INFO["model"]}


@app.post("/predict")
def predict(house: HouseIn):
    return predict_price(house.model_dump())
