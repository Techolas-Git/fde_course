import type { Recipe } from "./types";

// Mock data: typed, so a typo like diet: "fish" is caught before the app runs.
export const recipes: Recipe[] = [
  { id: 1, name: "Vegetable stew", diet: "vegan", minutes: 30, ingredients: ["potato", "carrot", "coconut milk"], spiceLevel: 1 },
  { id: 2, name: "Kadala curry", diet: "veg", minutes: 45, ingredients: ["black chickpeas", "coconut", "onion"], spiceLevel: 3 },
  { id: 3, name: "Egg roast", diet: "non-veg", minutes: 35, ingredients: ["egg", "onion", "tomato"], spiceLevel: 4 },
];
