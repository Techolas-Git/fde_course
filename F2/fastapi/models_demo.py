# F2.06 · Pydantic on its own: what a model accepts and what it rejects
from pydantic import BaseModel, Field, ValidationError


class MealPlanRequest(BaseModel):
    ingredients: list[str] = Field(min_length=1)    # required, at least 1 item
    dietary_needs: list[str] = []                    # optional, default empty
    days: int = Field(default=3, ge=1, le=7)         # optional, 1 to 7


good = MealPlanRequest(ingredients=["rice", "coconut", "curry leaves"], days=2)
print(good)
print(good.model_dump())

# "2" is a string, but Pydantic converts it to the int 2
print(MealPlanRequest(ingredients=["egg"], days="2").days)

try:
    MealPlanRequest(ingredients=[], days=10)
except ValidationError as e:
    print(e.error_count(), "validation errors")
    for err in e.errors():
        print(err["loc"], "->", err["msg"])
