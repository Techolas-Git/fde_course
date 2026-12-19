# F2.06 · full create/read/update/delete with status codes (data kept in memory)
# Run:  uvicorn crud_items:app --reload
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(title="Snacks API")


class SnackIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    price: int = Field(gt=0)          # in rupees


class Snack(SnackIn):
    id: int


snacks: dict[int, Snack] = {}
next_id = 1


@app.get("/snacks", response_model=list[Snack])
def list_snacks():
    return list(snacks.values())


@app.post("/snacks", response_model=Snack, status_code=status.HTTP_201_CREATED)
def create_snack(data: SnackIn):
    global next_id
    snack = Snack(id=next_id, **data.model_dump())
    snacks[next_id] = snack
    next_id += 1
    return snack


@app.get("/snacks/{snack_id}", response_model=Snack)
def get_snack(snack_id: int):
    if snack_id not in snacks:
        raise HTTPException(status_code=404, detail="Snack not found")
    return snacks[snack_id]


@app.put("/snacks/{snack_id}", response_model=Snack)
def update_snack(snack_id: int, data: SnackIn):
    if snack_id not in snacks:
        raise HTTPException(status_code=404, detail="Snack not found")
    snacks[snack_id] = Snack(id=snack_id, **data.model_dump())
    return snacks[snack_id]


@app.delete("/snacks/{snack_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_snack(snack_id: int):
    if snacks.pop(snack_id, None) is None:
        raise HTTPException(status_code=404, detail="Snack not found")
