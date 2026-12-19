"""Write dealer_dashboard.csv for Power BI / Tableau.
TODO 1: get an estimate for EVERY car with cross_val_predict (5 folds), so no car is judged by a model that saw its own price.
TODO 2: gap_pct = (price - estimate) / estimate * 100;  below_estimate = gap_pct <= -25
TODO 3: save the CSV and print how many cars are 25%+ below the estimate."""
