// A tiny in-memory store. Data is lost when the server restarts;
// A later step can swap this for PostgreSQL.
import type { NewRecipe, Recipe } from "./schemas.js";

let recipes: Recipe[] = [];
let nextId = 1;

export function listRecipes(): Recipe[] {
  return recipes;
}

export function addRecipe(data: NewRecipe): Recipe {
  const recipe = { id: nextId++, ...data };
  recipes.push(recipe);
  return recipe;
}

export function deleteRecipe(id: number): boolean {
  const before = recipes.length;
  recipes = recipes.filter((r) => r.id !== id);
  return recipes.length < before;
}

export function resetStore(): void {
  recipes = [];
  nextId = 1;
}
