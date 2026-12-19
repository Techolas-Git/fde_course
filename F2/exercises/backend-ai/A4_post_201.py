# A4 · POST /enquiries creates an enquiry and returns it with status 201 and an id.
# Body: {"name": str (required), "phone": str of exactly 10 digits, "course": str}
from fastapi import FastAPI

app = FastAPI()

# your model + route here
