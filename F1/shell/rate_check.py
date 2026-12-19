#!/usr/bin/env python3
# Shell practice: make me executable and run me as ./rate_check.py
#   chmod +x rate_check.py
#   ./rate_check.py

rate = 84.25
limit = 84.00

if rate > limit:
    print(f"ALERT: USD->INR {rate} is above your limit of {limit}")
else:
    print("No alert today")
