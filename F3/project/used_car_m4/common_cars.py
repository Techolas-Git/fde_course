"""Shared pieces for the used-car milestone 4 (reference solution)."""
import sys, pathlib
WEEK = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WEEK))
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from common.boost import make_booster

DATA = WEEK / "data" / "used_cars_clean.csv"
NUM = ["car_age", "km_driven"]
CAT = ["brand", "model", "fuel", "transmission", "owner", "city"]


def pipeline():
    prep = ColumnTransformer([("num", Pipeline([("fill", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), NUM),
                              ("cat", OneHotEncoder(handle_unknown="ignore"), CAT)])
    return Pipeline([("prep", prep), ("m", make_booster("regressor", n_estimators=400, max_depth=4, learning_rate=0.05))])
