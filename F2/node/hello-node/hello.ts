// Node.js runs JavaScript (and, with tsx, TypeScript) outside the browser.
type Dish = { name: string; priceRs: number };

const menu: Dish[] = [
  { name: "Appam with stew", priceRs: 120 },
  { name: "Kerala parotta", priceRs: 30 },
  { name: "Fish moilee", priceRs: 260 },
];

const total = menu.reduce((sum, d) => sum + d.priceRs, 0);
console.log(`Node version: ${process.version}`);
console.log(`Dishes: ${menu.map((d) => d.name).join(", ")}`);
console.log(`Total: ₹${total}`);
