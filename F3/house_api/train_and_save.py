"""F3.24 demo, step 1: train the winning house model ONCE and save it to a file.
The API loads this file; it never trains. Run: python3 train_and_save.py"""
import sys, json, pathlib, warnings
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
warnings.filterwarnings("ignore")
import joblib
import numpy as np
from common.house_data import load, model_pipeline, split
from common.boost import make_booster, BOOSTER_NAME

X, y = load()
X_dev, X_test, y_dev, y_test = split(X, y)
model = model_pipeline(make_booster("regressor", n_estimators=300, max_depth=3, learning_rate=0.05)).fit(X_dev, y_dev)
mae = float(np.mean(np.abs(model.predict(X_test) - y_test)))

joblib.dump(model, HERE / "house_model.joblib")
info = {"model": f"Boosting (300 trees, depth 3, lr 0.05) via {BOOSTER_NAME}",
        "trained_on_rows": len(X_dev), "test_mae_lakh": round(mae, 1),
        "localities": sorted(X["locality"].unique()), "furnishing": sorted(X["furnishing"].unique())}
(HERE / "model_info.json").write_text(json.dumps(info, indent=2))
print(f"trained on {len(X_dev)} houses; test MAE ₹{mae:.1f} lakh")
print("saved house_model.joblib and model_info.json")
