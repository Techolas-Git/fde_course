"""F1.17: a careful API call: timeout, status code check, one retry."""
import time
import requests


def safe_get(url, params=None, retries=1):
    """Return the JSON dict, or None with a clear message. Retries once on timeouts and 5xx errors."""
    for attempt in range(1, retries + 2):
        try:
            r = requests.get(url, params=params, timeout=5)
        except requests.exceptions.Timeout:
            print(f"Attempt {attempt}: timed out")
        except requests.exceptions.ConnectionError:
            print(f"Attempt {attempt}: cannot connect (check the internet)")
            return None
        else:
            if r.status_code == 200:
                return r.json()
            if r.status_code == 429:
                wait = r.headers.get("Retry-After")
                print(f"429: too many requests. Slow down; try again in {wait} s")
                return None
            if r.status_code < 500:
                print(f"{r.status_code}: our request is wrong, retrying won't help")
                return None
            print(f"Attempt {attempt}: server error {r.status_code}")
        time.sleep(1)
    return None


if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    load_dotenv()
    base = os.getenv("FX_URL", "https://api.frankfurter.dev")
    print(safe_get(f"{base}/v1/latest", {"base": "USD", "symbols": "INR"}))
    print(safe_get(f"{base}/v1/latest", {"base": "USD", "symbols": "XYZ"}))
