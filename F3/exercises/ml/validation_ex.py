"""F3.16–F3.20 · Validation and ensemble exercises V1–V4 (starter).
Run from F3/:  python3 exercises/ml/validation_ex.py   — fill in every TODO."""
import sys
sys.path.insert(0, "demo"); sys.path.insert(0, ".")
from house_ml import load, model_pipeline
X, y = load()

# V1 (F3.18, in class): linear regression with 5 different single 80/20 splits (random_state 0–4) vs 5-fold CV.
#     Print all 5 single-split MAEs, then the CV mean ± std. Which number would you report to a client?
# TODO

# V2 (F3.18, in class): open exercises/ml/leaky/leaky_1.py, leaky_2.py, leaky_3.py. Run each.
#     For each: name the leak (checklist item), explain it in one sentence, fix it, and rerun.
#     Write your answers in exercises/ml/leaky/ANSWERS.md

# V3 (F3.18, homework): random forest vs boosting (common.boost.make_booster) on data/kochi_rent.csv,
#     5-fold CV MAE for each. Which wins, by how much, and is the gap bigger than the ± ?
# TODO

# V4 (F3.18, homework): distance_to_city_km is a top feature for house prices. Write 3–4 sentences on why
#     that does NOT prove distance causes the price. Hint: group by locality.
# TODO
