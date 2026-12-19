"""Course-made data for the leave bot (Periyar Pumps is a made-up company). Same files every run."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent / "data"
rng = random.Random(7)
first = ["Anil", "Bindu", "Deepa", "Faisal", "Gokul", "Jaya", "Kiran", "Lissy", "Manoj", "Nisha", "Pradeep", "Rekha",
         "Sajan", "Suma", "Thomas", "Vidya"]
last = ["K", "M", "Nair", "Pillai", "Varghese", "Menon", "Joseph", "Thomas", "Rao", "Iyer"]
locs = ["Kalamassery", "Coimbatore"]
HERE.mkdir(exist_ok=True)
with open(HERE / "employees.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["employee_id", "name", "location", "phone", "casual_per_year", "sick_per_year"])
    for i in range(1, 401):
        w.writerow([f"PP{1000 + i}", f"{rng.choice(first)} {rng.choice(last)}", rng.choice(locs),
                    f"9{rng.randint(100000000, 999999999)}", 12, 10])
with open(HERE / "leave_ledger.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["employee_id", "date", "type", "days"])
    for _ in range(12000):
        d = date(2026, 1, 1) + timedelta(days=rng.randint(0, 340))
        w.writerow([f"PP{1000 + rng.randint(1, 400)}", d.isoformat(), rng.choice(["casual", "sick", "casual"]),
                    rng.choice([1, 1, 1, 0.5, 2])])
print("wrote data/employees.csv and data/leave_ledger.csv (course-made)")
