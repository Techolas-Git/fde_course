# F1.08 · Importing our own module, plus one that comes with Python
import json                       # comes with Python
import rate_tools                 # our file: rate_tools.py in this folder
from rate_tools import to_inr     # bring in just one function

print("use_tools.py says: my __name__ is", __name__)
print(rate_tools.average([84.47, 84.31]))
print(to_inr(100, 84.47))
print(json.dumps({"ok": True}))
