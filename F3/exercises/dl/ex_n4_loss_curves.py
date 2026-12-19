"""N4 · Spot overfitting. data/loss_curves.csv has two training runs (A and B) on the same digits task:
run, epoch, train_loss, val_loss.
TODO 1: plot (or print every 10th epoch of) train and validation loss for each run.
TODO 2: which run overfits? From which epoch? What would early stopping keep?
TODO 3: name two fixes for the overfitting run."""
import pathlib
import pandas as pd
df = pd.read_csv(pathlib.Path(__file__).resolve().parent / "data" / "loss_curves.csv")
print(df.head())
