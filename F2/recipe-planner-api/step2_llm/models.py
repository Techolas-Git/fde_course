from pydantic import BaseModel, Field


class MealPlanRequest(BaseModel):
    ingredients: list[str] = Field(min_length=1)
    dietary_needs: list[str] = []
    days: int = Field(default=3, ge=1, le=7)


class Meal(BaseModel):
    name: str
    uses: list[str]          # which of the user's ingredients it uses
    minutes: int = Field(gt=0)


class DayPlan(BaseModel):
    day: int = Field(ge=1)
    breakfast: Meal
    lunch: Meal
    dinner: Meal


class MealPlan(BaseModel):
    days: list[DayPlan]
    shopping_list: list[str] = []
