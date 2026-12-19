# B1: Bridge · ML essentials and problem decomposition

FDE Program, Techolas AI Wing × Ztwin. B1 is mostly talking and whiteboards; the code is small demos that make the numbers on the slides real. Unzip into `~/ai-engineer/B1`.

## What's here
| Folder | What it is | Units |
|---|---|---|
| `demos/` | 7 short Python demos + `b1_demos.ipynb` (same code, outputs included) | B1.01–B1.02 |
| `drills/` | 40 rapid-fire drill cards (CSV) and 10 whiteboard prompts | B1.01–B1.02 |
| `decomposition/` | the 6-step worksheet, the 10-point scorecard, practice prompt cards | B1.03–B1.04, homework |
| `practice-set/` | the 50 ML interview questions, answer template, buddy checklist, recording instructions | B1.04, homework |

## Run the demos
```bash
cd demos
python3 bayes_metrics.py        # Bayes, precision, recall, F1 (B1.01)
python3 roc_auc.py              # ROC curve and AUC, saves roc_points.npz (B1.01)
python3 bias_variance_l1l2.py   # bias vs variance, L1 vs L2 (B1.01)
python3 cv_leakage.py           # cross-validation, leakage, imbalanced data (B1.01)
python3 neuron_optimisers.py    # one backprop step, SGD vs Adam (B1.02)
python3 convolution.py          # convolution and max pooling by hand (B1.02)
python3 attention_embeddings.py # embeddings and attention with toy numbers (B1.02)
```
Needs Python 3.10+, NumPy and scikit-learn (`pip install numpy scikit-learn`). All data is synthetic, made for the course.

## Rules for B1
No AI tools in the drills, the decomposition rounds or Mock online assessment 2. You can use them to *check* your practice-set answers afterwards, never to write them.
