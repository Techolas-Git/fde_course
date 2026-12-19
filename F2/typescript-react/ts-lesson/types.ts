// F2.03 · TypeScript basics. Check:  npx tsc --noEmit   Run:  npx tsx types.ts

// 1. Type annotations: say what a variable holds
const city: string = "Thrissur";
let cups: number = 2;
const isOpen: boolean = true;

// 2. Typed function: parameter types and the return type
function priceWithGst(price: number, rate = 0.18): number {
  return Math.round(price * (1 + rate));
}

// 3. Arrays
const pincodes: number[] = [682001, 680001, 695001];

// 4. Union types: one of a few allowed values
type Diet = "veg" | "vegan" | "non-veg";
const myDiet: Diet = "veg";

// 5. Interfaces: the shape of an object
interface Recipe {
  id: number;
  name: string;
  diet: Diet;
  minutes: number;
  ingredients: string[];
  spiceLevel?: number;          // ? = optional: may be missing
}

const stew: Recipe = {
  id: 1,
  name: "Vegetable stew",
  diet: "vegan",
  minutes: 30,
  ingredients: ["potato", "carrot", "coconut milk"],
};

function describe(r: Recipe): string {
  const spice = r.spiceLevel ?? 1;        // ?? = use 1 if spiceLevel is missing
  return `${r.name} (${r.diet}) · ${r.minutes} min · spice ${spice}/5`;
}

console.log(city, cups, isOpen, myDiet);
console.log(priceWithGst(250), pincodes.length);
console.log(describe(stew));
console.log(describe({ ...stew, id: 2, name: "Kadala curry", diet: "veg", spiceLevel: 3 }));
