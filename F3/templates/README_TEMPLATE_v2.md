# <Project name>

<One sentence: what it does, for whom.>

## Live link
- API: https://<your-app>.onrender.com/docs
- Dashboard: <shared Power BI / Tableau link>

## How to run
```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
<the commands, in order, that rebuild everything from data/raw>
python -m pytest -q
```

## Evals
| Model | 5-fold cross-validated MAE (₹) |
|---|---|
| Baseline (median price) | ₹… |
| Linear regression | ₹… |
| XGBoost | ₹… |

- **Test MAE** (held-back rows, used once): ₹…
- **Where it fails:** <price band / brand / age where the error is biggest, with numbers>
- **No leakage because:** <what sits inside the pipeline; when the test set was used>

## Assumptions
- …

## Limits
- …

## Data source and licence
<Where it came from, link, licence name. If no licence was shown, say you used the course file.>

## Demo video
<link, 2 minutes>
