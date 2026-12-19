// TS exercise 2: write an interface called Recipe so that the code below type-checks.
// Rules: diet can only be "veg", "vegan" or "non-veg"; servings is optional.
// Then add a third recipe of your own.

// interface Recipe { ... }

const breakfast: Recipe[] = [
  { name: "Puttu", diet: "vegan", minutes: 20, ingredients: ["rice flour", "coconut"] },
  { name: "Egg appam", diet: "non-veg", minutes: 25, ingredients: ["rice batter", "egg"], servings: 2 },
];

function quick(list: Recipe[], maxMinutes: number): string[] {
  return list.filter((r) => r.minutes <= maxMinutes).map((r) => r.name);
}

console.log(quick(breakfast, 20));
