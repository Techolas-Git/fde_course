# F3: Data, ML and interview essentials — course files (F3.01–F3.30, F3.31–F3.32)

Open the notebooks in Google Colab or in VS Code with the Jupyter extension (see the F3 Setup Guide and the F3 Setup Guide (data tools)). Put this folder in `~/ai-engineer/F3`. Run each notebook from its own folder so the `../data/` paths work.

| Folder | What's inside | Units |
|---|---|---|
| `notebooks/` | One worked notebook per unit: `vectors_and_matrices`, `probability`, `describing_data_and_testing`, `metrics` | F3.01–F3.04 |
| `notebooks/` | `numpy_pandas_basics`, `pandas_analysis_charts`, `excel_and_windows`, `dashboard_numbers` | F3.06–F3.09 |
| `exercises/maths/` | 16 exercises in 4 notebooks (V1–V4, P1–P4, S1–S4, M1–M4) with TODO cells | F3.01–F3.04 |
| `practice/maths_practice_10.ipynb` | Homework: 10 maths and statistics questions on the Kochi houses data | after F3.04 |
| `demo/house_demo_stats.py` | The house price predictor's statistics step (instructor demo). Run from this folder: `python3 demo/house_demo_stats.py` | F3.01–F3.04 |
| `mini-projects/rainfall_analysis.ipynb` | Practice mini-project: Kerala rainfall (not graded) | F3.07 |
| `sql/` | `00_setup.sql` (loads the tables into a database called `f3data`), `01_window_demo.sql` (demo with real output), `02_exercises.sql`, `sql_set5.sql` (homework) | F3.08 |
| `excel/kayal_sales.xlsx` | Sales and Products sheets plus an empty Summary sheet | F3.08 |
| `bi/` | DAX measures and the two target dashboard pictures | F3.09 |
| `project/used_car_m1_exploration.ipynb` | Graded project, milestone 1: the exploration checklist on the used-car data | F3.10 |
| `notebooks/profiling.ipynb`, `notebooks/cleaning.ipynb` | Profile, then clean, the messy house file `data/raw/kochi_housing_raw.xlsx` | F3.11–F3.12 |
| `data/raw/` | Client files, **never edited**: the messy house export, Kayal Mart daily branch files (`sales/`, CSV / Excel / JSON), `used_cars_kurian_addon.csv` | F3.11–F3.15 |
| `cleaning/`, `tests/` | Every house cleaning rule as a small function, with pytest tests (`python -m pytest -q` → 20 passed) | F3.12 |
| `pipeline/` | `house_pipeline.py` (ETL into PostgreSQL, safe to re-run), `common.py` (.env, a log file per run, Telegram alert), `naive_load.py` (what not to do) | F3.13 |
| `etl_exercise/kayal_etl.py`, `scripts/run_kayal.sh` | The ETL exercise starter and the wrapper cron calls | F3.13–F3.15 |
| `db/` | `dealer_db.sql` (an unfamiliar database) and `discover.sql` (schema discovery) | F3.11 |
| `templates/`, `demo/` | DATA_DICTIONARY, CLEANING_LOG and CLIENT_QUESTIONS templates; filled house-demo examples | F3.11–F3.14 |
| `project/used_car_m2_starter.ipynb` | Graded project, milestone 2: profile and clean the dealer's add-on with your F3.10 file | F3.14 |
| `exercises/data/tuition_enrolments.csv` | The messy file for the profiling and cleaning exercises | F3.11–F3.13 |
| `sql/sql_set6_setup.sql`, `interview-prep/` | SQL Set 6 (cleaning in SQL) and Interview Prep Set 9 starter | homework |
| `tools/mock_telegram.py`, `logs/` | A pretend Telegram API for practising alerts offline; one log file per pipeline run | F3.13 |
| `selfstudy/` | Optional: warehouse star schema (SQL) and a PySpark example (`spark_example.py`, `warehouse_star.sql`) | F3.31 |
| `notebooks/` | `ml_basics_regression`, `classification_text`, `cv_leakage_ensembles`, `clustering` (run from `notebooks/`; they find `common/` and `demo/` themselves) | F3.16–F3.19 |
| `demo/house_ml.py`, `demo/house_first_models.py`, `demo/house_compare.py`, `demo/boosting_by_hand.py` | The house price model demo: shared loader and Pipeline, first models, the cross-validated comparison (writes `demo/MODEL_COMPARISON_house.md`), boosting by hand. Run from this folder: `python3 demo/house_first_models.py` | F3.16–F3.18 |
| `common/` | `boost.py` (XGBoost, or scikit-learn's GradientBoosting if XGBoost isn't installed) and `sms_features.py` (7 hand-made SMS features) | F3.17–F3.19 |
| `exercises/ml/` | Starters for R1–R4, C1–C4, V1–V4, K0–K2, and the three leaky pipelines in `exercises/ml/leaky/`. Run from this folder, e.g. `python3 exercises/ml/regression_ex.py` | F3.16–F3.19 |
| `mini-projects/spam_classifier/` | Graded mini-project starter: data loader, pipeline skeleton, tests, README template, AI use log. Branch: `f3-spam-[name]` | F3.17–F3.20 |
| `project/used_car_m3_starter.py` | Graded project, milestone 3: baseline, linear regression and boosting with 5-fold CV | F3.19 |
| `templates/MODEL_COMPARISON.md`, `templates/EVALS_SECTION.md` | The comparison table and README Evals templates | F3.18–F3.20 |
| `notebooks/` | `pytorch_basics`, `digits_classifier`, `tokens_embeddings`: run these in **Google Colab** (PyTorch; the tokens notebook downloads tokenizers and a 90 MB embedding model, so it needs internet) | F3.21–F3.23 |
| `demo/` (deep learning and NLP) | `neuron_by_hand.py`, `gradient_descent_1d.py`, `autograd_check_numpy.py`, `house_nn_numpy_loop.py`, `house_nn_vs_boosting.py`, `digits_numpy.py`, `tokens_three_languages.py`, `attention_toy.py`, `generate_toy.py`, `temperature.py`, `embeddings_toy.py` run on any laptop; `house_nn_torch.py`, `pytorch_basics_torch.py`, `digits_torch.py` need PyTorch (Colab) | F3.21–F3.23 |
| `common/` (deep learning) | `nn_numpy.py` (a small network with forward and backward written out in NumPy), `mini_bpe.py` (the course mini-tokenizer), `house_data.py` (shared house loader) | F3.21–F3.24 |
| `exercises/dl/` | Starters for N1–N5, T1, T4 and E1 (data in `exercises/dl/data/`). Run from this folder, e.g. `python3 exercises/dl/ex_n1_neuron.py` | F3.21–F3.23 |
| `house_api/` | The house price API: `train_and_save.py` (train once, save), `model.py` (load once, predict), `app.py` (FastAPI), `try_requests.py`, `tests/`. Run `python3 house_api/train_and_save.py` from this folder, then `bash house_api/run.sh` and open http://127.0.0.1:8000/docs | F3.24 |
| `dashboard/` | `make_dashboard_data.py` writes `house_predictions.csv` and `locality_trends.csv` for Power BI or Tableau, and `dashboard_preview.png` | F3.24 |
| `project/used_car_m4/` | Graded project, milestone 4: the dealer API (POST /predict is your TODO), tests, `dealer_dashboard_data.py`, `AI_USE_LOG.md`, `MEMO_PEER_REVIEW_CHECKLIST.md`. Run from inside the folder | F3.24–F3.25 |
| `tools/` (project close) | `self_score.py` + `self_score.csv` (rubric self-score, names your 3 biggest gaps), `readme_check.py` (15 README checks), `smoke_test.py` (pass your own sample; it picks the bad-input field itself, or name it as a 3rd argument), `demo_timer.py`, `freeze_check.py` (run before the code freeze) | F3.26–F3.29 |
| `templates/` (project close) | `README_TEMPLATE_v2.md`, `FINDINGS_MEMO_TEMPLATE.md`, `REVIEW_CHECKLIST.md`, `DEMO_SCRIPT.md`, `.github/PULL_REQUEST_TEMPLATE.md` (copy `.github/` into your repo root) | F3.26–F3.28 |
| `examples/` | `self_score_blank.csv`, `README_weak.md`, `memo_weak_car.md`, `memo_strong_house.md`, `sample_input.json` (house), `sample_input_car.json` (used car) | F3.26–F3.28 |
| `sql/sql_set7_setup.sql`, `sql/sql_set7_questions.sql` | Homework: SQL Set 7, mixed review (load into a database called `practice13`) | F3.30 |
| `selfstudy/cv/leaf_classifier_starter.ipynb` | Optional: the leaf image classifier (Colab; about 830 MB download once) | F3.32 |
| `data/` | CSV files, all **synthetic** (invented for teaching) | all |

## Set up the database (F3.08)
```
cd ~/ai-engineer/F3/sql
createdb f3data
psql -d f3data -f 00_setup.sql
psql -d f3data -c "SELECT COUNT(*) FROM sales;"   # 16626
```

## Set up the pipeline database (F3.13)
```
cd ~/ai-engineer/F3
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then edit DATABASE_URL and the Telegram values; never commit .env
createdb f3etl
python -m pytest -q            # 20 passed
python -m pipeline.house_pipeline   # run 1: inserted 480; run 2: inserted 0, updated 480
```
`f3data` (F3.08–F3.09) and `f3etl` (F3.13–F3.15) are separate databases: both have a `houses` table with different columns.

Practise alerts without internet: run `python3 tools/mock_telegram.py` in a second terminal and set `TELEGRAM_API_BASE=http://localhost:8081` in `.env`.

Schedule the ETL with cron (`crontab -e`; check whether the server clock is IST or UTC with `date`):
```
15 23 * * * /home/[you]/ai-engineer/F3/scripts/run_kayal.sh
```

## Data files
- `kochi_houses.csv`: 43 houses: locality, area_sqft, bedrooms, age_years, distance_km, price_lakh (3 luxury homes are deliberate outliers) (F3.01–F3.04)
- `whatsapp_ab_test.csv`: one row per person messaged: message (A or B), enquired (1/0); 500 per message
- `emails_labelled.csv`: 20 emails with actual and predicted spam labels
- `startup_salaries.csv`: 14 monthly salaries (₹ thousand), one founder outlier
- `icecream_drownings.csv`: 12 months of temperature, ice-cream sales and drowning incidents
- `learner_survey.csv`: invented survey for the 2 × 2 conditional probability table (not real program results)
- `kochi_housing.csv`: 480 listings in 10 Kochi localities, prices in ₹ lakh; some missing bathrooms/furnishing values (F3.06–F3.09 instructor demo)
- `kayal_sales_2025.csv`, `kayal_branches.csv`, `kayal_products.csv`: 16,626 sales / 6 branches / 16 products at Kayal Mart, a fictional Kerala shop chain
- `customers.csv`, `orders.csv`: 12 customers and 41 orders for merge practice (one customer has no orders; one order has an unknown customer)
- `employees.csv`: 20 salaries by department, with a tie, for ranking practice
- `kerala_rainfall.csv`: monthly rainfall for 14 districts, 2001–2024, in the IMD layout. Synthetic: real IMD data is on data.gov.in under the Government Open Data Licence – India
- `used_cars_kerala.csv`: 905 used-car listings for the graded project, with problems left in on purpose for F3.11–F3.13 (missing values, duplicates, upper-case brands, impossible kilometres)

- `data/raw/*`: messy client exports for F3.11–F3.15 (synthetic, problems planted on purpose)
- `exercises/data/tuition_enrolments.csv`: Bright Path Tuition Centre enrolments (synthetic, messy)
- `house_clean.csv`: 480 Kochi listings, a stand-in for the cleaned house data (F3.16–F3.18); `kochi_rent.csv`: 300 flat rents in ₹/month (exercises R, V3)
- `sms_course_india.csv`: 1,460 course-made Indian-style SMS (OTPs, bank alerts, chats; KYC, lottery, loan and job scams), with exact duplicates on purpose: drop them before splitting (F3.17–F3.20)
- `used_cars_clean.csv`: 900 cars, a stand-in for your milestone 2 clean file (F3.19); `kayal_customers.csv`: 400 Kayal Mart loyalty-card summaries for clustering (F3.19); `ten_sentences.txt` (exercise C3)
- `bpe_training_english.txt` (training text for the course mini-tokenizer), `sentences20.txt` (the embeddings notebook), `sentences10_ex.txt` (exercise E1) (F3.23)
- The digits in F3.22 are scikit-learn's built-in copy of the UCI handwritten digits (1,797 images, CC BY 4.0): no download
- Optional: the public UCI SMS Spam Collection (Almeida & Hidalgo, 2011, CC BY 4.0): download `sms+spam+collection.zip` from https://archive.ics.uci.edu/dataset/228/sms+spam+collection and put `SMSSpamCollection` in `data/`; the spam loader adds it automatically

### Kochi house data: which file when
All four are course-made. They tell one story, but each unit gets the version it needs:

| File | Rows | Used in | What it is |
|---|---|---|---|
| `kochi_houses.csv` | 43 | F3.01–F3.04 | A small hand-sized sample for the maths and statistics units (columns `distance_km`, `age_years`) |
| `kochi_housing.csv` | 480 | F3.06–F3.09 | The listings with gaps left in on purpose (14 missing bathrooms, 19 missing furnishing) for pandas, SQL and Power BI |
| `data/raw/kochi_housing_raw.xlsx` | 500 → 480 | F3.11–F3.15 | A separate client file: the Kochi Homes Realty export, in the agency's own columns (`Listing ID`, `BHK`, `Agent Phone` …). Cleaning it gives 480 listings in that layout, not the same table as below |
| `house_clean.csv` | 480 | F3.16–F3.24 | `kochi_housing.csv` with missing furnishing set to `Unknown`; bathrooms stay missing and the model pipeline fills them. Everyone starts the ML units from this same table so results can be compared |

`dashboard/house_predictions.csv` holds the model's test-set predictions for houses from `house_clean.csv`.

### Using an open dataset in your own project
Class demos and graded starters use course-made data, so everyone's outputs match. For extensions, your own projects and your portfolio you may bring an open dataset (Kaggle, data.gov.in, UCI, Hugging Face, Wikivoyage, OpenStreetMap):
- **Allowed licences:** CC0 / public domain, CC BY, CC BY-SA, ODC-BY, ODbL, Government Open Data Licence – India, and CC BY-NC for your own learning work.
- **Not allowed:** "unknown" or no licence, "other (specified in description)" with no clear terms, data scraped from a website against its terms, and any data about real, identifiable people.
- **Non-commercial (NC) data never goes into work for a real business** (a client, the capstone partner, anything that is sold): there, use CC0, CC BY, CC BY-SA, ODC-BY, ODbL or government open data only.
- Fill in `templates/DATA_SOURCES.md` (source link, licence, date downloaded, what you changed) and credit the source in your README and demo.


Libraries: `numpy`, `scipy`, `pandas`, `matplotlib`, `openpyxl`, `scikit-learn`, `joblib`, `xgboost` (all preinstalled in Colab). Without XGBoost, `common/boost.py` falls back to scikit-learn's GradientBoosting and says so; the boosting numbers in the F3.18–F3.24 materials came from that fallback. F3.21–F3.23 use `torch` (in Colab already; on a laptop the CPU build is fine) and, in the tokens notebook only, `tiktoken`, `transformers` and `sentence-transformers` (Colab, internet). F3.24 uses `fastapi`, `uvicorn` and `httpx` (for the test client); checked with FastAPI 0.168. PostgreSQL 16 for `sql/` and the pipelines; `psycopg` 3 and `python-dotenv` for F3.13. PySpark (optional, F3.31) is not in requirements.txt. Checked with NumPy 2.5, SciPy 1.18, pandas 3.0, scikit-learn 1.9. On pandas 2.x (common in Colab), text columns show `object` instead of `str`; everything else is the same.

## Run the house price API (F3.24)
```
cd ~/ai-engineer/F3
python3 house_api/train_and_save.py     # trained on 384 houses; test MAE ₹12.1 lakh
bash house_api/run.sh                   # then open http://127.0.0.1:8000/docs
cd house_api && python3 -m pytest -q    # 5 passed
```
Running `python -m pytest -q` from the F3 folder runs only `tests/` (the cleaning tests); the API, milestone 4 and spam tests run inside their own folders.
