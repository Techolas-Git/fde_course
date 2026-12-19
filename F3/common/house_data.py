"""House price data for the F3.21–F3.24 demos (same file and preparation as F3.16–F3.18).

    from common.house_data import load, preprocessor, split
"""
from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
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
    """Learns medians, scales and categories from the TRAINING rows only."""
    num = Pipeline([("fill", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    cat = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    return ColumnTransformer([("num", num, NUMERIC), ("cat", cat, CATEGORICAL)])


def model_pipeline(model):
    return Pipeline([("prep", preprocessor()), ("model", model)])


def split(X, y):
    """Same 80/20 split as F3.16–F3.18: 384 development rows, 96 test rows."""
    return train_test_split(X, y, test_size=0.2, random_state=42)
