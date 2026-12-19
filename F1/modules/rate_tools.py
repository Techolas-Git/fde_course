# F1.08 · A module is just a .py file whose functions other files can import.
# Run it directly:   python3 rate_tools.py
# Or import it:      python3 use_tools.py

def average(rates):
    return sum(rates) / len(rates)


def to_inr(usd, rate):
    return usd * rate


print("rate_tools.py says: my __name__ is", __name__)

if __name__ == "__main__":
    # Only runs when you start THIS file with python3 rate_tools.py
    print("Testing average:", average([84.12, 84.30, 84.05]))
