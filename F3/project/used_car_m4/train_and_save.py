"""M4 step 1: train the milestone-3 winner once and save it, with its honest test error."""
import json, pathlib, warnings
warnings.filterwarnings("ignore")
import joblib, numpy as np, pandas as pd
from sklearn.model_selection import train_test_split
from common_cars import DATA, NUM, CAT, pipeline
from common.boost import BOOSTER_NAME

HERE = pathlib.Path(__file__).resolve().parent
df = pd.read_csv(DATA)
X, y = df[NUM + CAT], df["price_lakh"]
X_dev, X_test, y_dev, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = pipeline().fit(X_dev, y_dev)
mae = float(np.mean(np.abs(model.predict(X_test) - y_test)))
joblib.dump(model, HERE / "used_car_model.joblib")
(HERE / "model_info.json").write_text(json.dumps({
    "model": f"Boosting (400 trees, depth 4, lr 0.05) via {BOOSTER_NAME}", "test_mae_lakh": round(mae, 2),
    "brands": sorted(df.brand.unique()), "models": sorted(df.model.unique())}, indent=2))
print(f"trained on {len(X_dev)} cars; test MAE ₹{mae * 100000:,.0f}")
