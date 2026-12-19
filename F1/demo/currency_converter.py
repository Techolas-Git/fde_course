# Build (F1.04): currency converter with a rate-limit warning
# This is the alert rule from the instructor demo, in miniature.

print("=== USD to INR converter ===")

amount = float(input("Amount in USD: "))
rate = float(input("Today's rate (1 USD = ? INR): "))
limit = float(input("Warn me if the rate goes above: "))

inr = amount * rate
print(f"{amount:.2f} USD = {inr:.2f} INR")

if rate > limit:
    print(f"WARNING: the rate {rate} is above your limit of {limit}.")
elif rate == limit:
    print("Heads up: the rate is exactly at your limit.")
else:
    print(f"The rate is {limit - rate:.2f} below your limit. No alert.")

if amount >= 10000:
    print("Note: this is a large transfer. Double-check before sending.")
