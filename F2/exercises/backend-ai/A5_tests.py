# A5 · Write 3 tests with TestClient for your A4 app:
#   1. a good enquiry returns 201 and has an "id"
#   2. a 9-digit phone returns 422
#   3. a missing name returns 422
# Run: pytest -q A5_tests.py
from fastapi.testclient import TestClient

from A4_post_201 import app

client = TestClient(app)
