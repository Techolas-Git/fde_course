"""F3.16–F3.20 · Clustering exercises K1–K2 (starter). Data: data/kayal_customers.csv (Kayal Mart loyalty cards).
Run from F3/:  python3 exercises/ml/clustering_ex.py   — fill in every TODO."""
import pandas as pd
df = pd.read_csv("data/kayal_customers.csv")
COLS = ["visits_per_month", "avg_basket_inr", "weekend_share", "groceries_share"]

# K0 (F3.19, in class): for k = 2..7 print inertia and silhouette on SCALED data. Which k?
# TODO

# K1 (F3.19, in class): KMeans(n_clusters=4, n_init=10, random_state=42) on unscaled df[COLS] and on scaled data.
#     Print the cluster centres (mean of each column) and sizes for both. Why are they so different?
# TODO

# K2 (F3.19, homework): give 3 of the scaled clusters a short name and one sentence each for the shop owner,
#     plus one thing the owner could do for that group (offer, timing, stock).
# TODO
