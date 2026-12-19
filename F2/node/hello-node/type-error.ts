// TypeScript catches this BEFORE the code runs. Try: npx tsc --noEmit type-error.ts
type Dish = { name: string; priceRs: number };
const dish: Dish = { name: "Biryani", priceRs: "180" };
console.log(dish);
