from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


# TODO 3: test that POST /notes returns 201 and echoes the title


# TODO 4: test that GET /notes/12345 returns 404
