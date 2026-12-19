# F1.13: assert = "this must be true, or stop".
# Run: python3 assert_basics.py   (the last assert fails on purpose)


def gst(amount, rate=18):
    """Return the GST on an amount, rounded to 2 decimals."""
    return round(amount * rate / 100, 2)


assert gst(100) == 18
assert gst(250, 5) == 12.5
print("first two checks passed")
assert gst(99) == 17.82, "GST on ₹99 should be ₹17.82"
assert gst(1000) == 108, "GST on ₹1000 should be ₹180"
print("you will not see this line")
