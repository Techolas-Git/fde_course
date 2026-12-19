# F1.07 · Where am I, and where is my file?
# Run it twice: once from inside files_csv, once from F1 (python3 files_csv/paths_demo.py)
from pathlib import Path

print("I am running in (cwd):", Path.cwd())

here = Path(__file__).parent              # the folder this script lives in
print("This script lives in:  ", here)

data_file = here / "data" / "expenses.csv"   # / joins path parts
print("Data file:", data_file)
print("Exists?", data_file.exists())

relative = Path("data/expenses.csv")      # relative: starts from the cwd
print("Relative path exists from here?", relative.exists())
print("Absolute version:", relative.absolute())
