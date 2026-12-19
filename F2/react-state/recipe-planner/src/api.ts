import type { MealPlan, PlanRequest, Recipe } from "./types";

// F2.04 (step 1): read MOCK JSON files from the public/ folder.
// The rest of the app only calls these two functions, so in F2.05 we change this file and nothing else.

export async function getRecipes(): Promise<Recipe[]> {
  const res = await fetch("/recipes.json");
  if (!res.ok) throw new Error(`Could not load recipes (HTTP ${res.status})`);
  return res.json();
}

export async function getPlan(request: PlanRequest): Promise<MealPlan> {
  console.log("Mock mode: ignoring", request);
  const res = await fetch("/mock-plan.json");
  if (!res.ok) throw new Error(`Could not load the plan (HTTP ${res.status})`);
  return res.json();
}
