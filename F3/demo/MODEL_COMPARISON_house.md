# Model comparison: house price predictor (F3.16–F3.20)

Metric: MAE in ₹ lakh (average miss). 5-fold cross-validation on 384 development rows; 96 test rows kept aside and used once.

| Model | Settings | CV MAE (₹ lakh) | Notes |
|---|---|---|---|
| Baseline (median) | the bar to beat | 31.9 ± 2.8 | |
| Linear regression | easy to explain | 14.2 ± 1.3 | |
| Decision tree (tuned) | depth 5, leaf 1 from grid search | 15.0 ± 1.5 | |
| Random forest (300 trees) | min_samples_leaf=2 | 12.7 ± 1.9 | |
| Boosting (300 trees, depth 3, lr 0.05) **(chosen)** | sklearn GradientBoosting (XGBoost not installed) | 11.3 ± 1.4 | |

Final test MAE of the chosen model: **₹12.1 lakh** (baseline ₹37.1 lakh).
