"""API exercise 2: print a clear message for each status code.
The mock answers http://localhost:8000/status/<code> with that status code."""
import requests

MOCK = "http://localhost:8000"


def explain(code):
    # TODO: return a short, friendly sentence for 200, 400, 401, 404, 429 and 500, and a fallback for others
    pass


for code in [200, 400, 401, 404, 429, 500]:
    r = requests.get(f"{MOCK}/status/{code}", timeout=5)
    print(r.status_code, "→", explain(r.status_code))
