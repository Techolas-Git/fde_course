import type { MealPlan, PlanRequest, Recipe } from "./types";

// F2.05 (step 2): call the ready-made backend instead of mock files.
// The backend address comes from .env (VITE_API_URL), never hard-coded here.
const API_URL = import.meta.env.VITE_API_URL;

export async function getRecipes(): Promise<Recipe[]> {
  const res = await fetch(`${API_URL}/recipes`); // GET = read
  if (!res.ok) throw new Error(`Could not load recipes (HTTP ${res.status})`);
  return res.json();
}

export async function getPlan(request: PlanRequest): Promise<MealPlan> {
  const res = await fetch(`${API_URL}/plan`, {
    method: "POST", // POST = create (a new plan)
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request), // object → JSON text
  });
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.detail ?? `Plan request failed (HTTP ${res.status})`);
  }
  return res.json();
}
