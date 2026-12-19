# A2 · GET /bus-fare?km=12  -> {"km": 12, "ac": false, "fare": 30}
#      GET /bus-fare?km=12&ac=true  -> {"km": 12, "ac": true, "fare": 45}
# Fare: ₹10 minimum, ₹2 per km after the first 2 km; AC buses cost 1.5x (round to whole rupees).
# km defaults to 2, ac defaults to false.
from fastapi import FastAPI

app = FastAPI()

# your route here
