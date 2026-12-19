"""Shared pieces for the house price demo (F3.16–F3.20). Import from the demo scripts and notebooks."""
from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATA = Path(__file__).resolve().parents[1] / "data" / "house_clean.csv"
NUMERIC = ["area_sqft", "bedrooms", "bathrooms", "age_years", "distance_to_city_km"]
CATEGORICAL = ["locality", "furnishing"]
TARGET = "price_lakh"


def load():
    df = pd.read_csv(DATA)
    return df[NUMERIC + CATEGORICAL], df[TARGET]


def preprocessor():
    """Learns medians, scales and categories from the TRAINING rows only (because it sits inside a Pipeline)."""
    num = Pipeline([("fill", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    cat = OneHotEncoder(handle_unknown="ignore")
    return ColumnTransformer([("num", num, NUMERIC), ("cat", cat, CATEGORICAL)])


def model_pipeline(model):
    return Pipeline([("prep", preprocessor()), ("model", model)])
