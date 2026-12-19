// F2.03 lab: this file has 6 type errors. Run  npx tsc --noEmit broken.ts  and fix them one by one.
// Rule: change the code so it is CORRECT, not just quiet. Never fix an error with `any`.

type Diet = "veg" | "vegan" | "non-veg";

interface MenuItem {
  name: string;
  price: number;
  diet: Diet;
  available?: boolean;
}

const menu: MenuItem[] = [
  { name: "Puttu and kadala", price: 70, diet: "veg" },
  { name: "Appam and stew", price: "90", diet: "vegan" },          // error 1
  { name: "Fish moilee", price: 220, diet: "fish" },                // error 2
  { name: "Avial", price: 80, diet: "veg", available: true },
];

function total(items: MenuItem[]): number {
  return items.reduce((sum, item) => sum + item.price, 0);
}

function findItem(name: string): MenuItem | undefined {
  return menu.find((m) => m.name === name);
}

const bill: string = total(menu);                                  // error 3
console.log(`Bill: ₹${bill}`);

const item = findItem("Avial");
console.log(item.price);                                           // error 4

function applyDiscount(price: number, percent: number): number {
  return price - (price * percent) / 100;
}
console.log(applyDiscount(200));                                   // error 5

const special: MenuItem = { name: "Payasam", cost: 60, diet: "veg" };  // error 6
console.log(special.name);
