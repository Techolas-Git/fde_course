import csv

DATA = "data"


def find_employee(emp_id):
    with open(f"{DATA}/employees.csv") as f:
        for row in csv.DictReader(f):
            if row["employee_id"] == emp_id:
                return row
    return None


def balance(emp):
    used = {"casual": 0.0, "sick": 0.0}
    with open(f"{DATA}/leave_ledger.csv") as f:
        for row in csv.DictReader(f):
            if row["employee_id"] == emp["employee_id"]:
                used[row["type"]] += float(row["days"])
    return {"casual": int(emp["casual_per_year"]) - used["casual"], "sick": int(emp["sick_per_year"]) - used["sick"]}
