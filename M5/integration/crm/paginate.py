"""Read every contact, page by page, and survive rate limits.

    python -m crm.paginate --page-size 100
"""
import argparse, time
from common.env import load_env
load_env()
from crm.hubspot import HubSpot

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--page-size", type=int, default=100)
    a = ap.parse_args()
    hs = HubSpot()
    t = time.time()
    rows = list(hs.list_all("contacts", ["firstname", "phone_e164"], page_size=a.page_size))
    print(f"read {len(rows)} contacts in {hs.calls} API calls ({time.time() - t:.1f}s)")
    print("first:", rows[0]["properties"]["firstname"], "| last:", rows[-1]["properties"]["firstname"])
    print("unique ids:", len({r["id"] for r in rows}))
