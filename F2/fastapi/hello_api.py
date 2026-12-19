# F2.06 · your first FastAPI app (written by hand, no AI tools)
# Run:  uvicorn hello_api:app --reload     then open http://127.0.0.1:8000/docs
from fastapi import FastAPI

app = FastAPI(title="Hello API")


@app.get("/")
def home():
    return {"message": "Namaskaram from FastAPI"}


# path parameter: part of the URL itself
@app.get("/hello/{name}")
def hello(name: str):
    return {"message": f"Hello, {name}!"}


# query parameters: ?city=Kochi&limit=2  (both have defaults, so both are optional)
CAFES = {
    "Kochi": ["Kashi Art Cafe", "Pai Dosa", "Fort House"],
    "Thrissur": ["Bharath Hotel", "Pathans"],
}


@app.get("/cafes")
def cafes(city: str = "Kochi", limit: int = 2):
    found = CAFES.get(city, [])
    return {"city": city, "count": len(found[:limit]), "cafes": found[:limit]}
