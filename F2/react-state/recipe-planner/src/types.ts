export type Diet = "veg" | "vegan" | "non-veg";

export interface Recipe {
  id: number;
  name: string;
  diet: Diet;
  minutes: number;
  ingredients: string[];
}

// What the form sends: the user's ingredients and diet
export interface PlanRequest {
  ingredients: string[];
  diet: Diet | "any";
}

// What comes back: one recipe per day
export interface DayPlan {
  day: string;
  recipe: Recipe;
  uses: string[]; // which of the user's ingredients this recipe uses
}

export interface MealPlan {
  days: DayPlan[];
  note: string;
}
