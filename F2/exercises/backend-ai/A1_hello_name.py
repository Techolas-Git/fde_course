# A1 · Add GET /hello/{name} that returns {"message": "Hello, <name>!"}
# Run: uvicorn A1_hello_name:app --reload   Try: http://127.0.0.1:8000/hello/Meera
from fastapi import FastAPI

app = FastAPI()

# your route here
