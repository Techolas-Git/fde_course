# The same "add a recipe" route in FastAPI (F2.06 style), to compare with Express.
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()
recipes: list[dict] = []


class NewRecipe(BaseModel):
    title: str = Field(min_length=3, max_length=80)
    ingredients: list[str] = Field(min_length=1)
    minutes: int = Field(gt=0, le=600)
    vegetarian: bool = False


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/recipes", status_code=201)
def add_recipe(data: NewRecipe):
    recipe = {"id": len(recipes) + 1, **data.model_dump()}
    recipes.append(recipe)
    return recipe
