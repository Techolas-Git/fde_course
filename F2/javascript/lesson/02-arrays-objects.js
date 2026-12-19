// F2.02 · Arrays (like Python lists) and objects (like Python dicts). Run with:  node 02-arrays-objects.js

const snacks = ["banana chips", "unniyappam", "pazham pori"];
snacks.push("achappam");                       // like .append()
console.log(snacks.length, snacks[0], snacks.at(-1));

// Objects: key → value
const order = { item: "masala dosa", price: 60, paid: false };
order.paid = true;
console.log(order.item, order["price"], order);

// Loops
for (const s of snacks) {                      // like: for s in snacks
  console.log("-", s);
}
for (let i = 0; i < 3; i++) {                  // like: for i in range(3)
  console.log("i =", i);
}

// map, filter, reduce: the three you will use every day in React
const menu = [
  { name: "Puttu", price: 40, veg: true },
  { name: "Fish curry", price: 180, veg: false },
  { name: "Avial", price: 90, veg: true },
];
const vegNames = menu.filter((d) => d.veg).map((d) => d.name);
const total = menu.reduce((sum, d) => sum + d.price, 0);
console.log(vegNames, total);

// Destructuring and spread (React uses these a lot)
const { name, price } = menu[0];
const updated = { ...menu[0], price: 45 };     // a NEW object; menu[0] is unchanged
console.log(name, price, updated, menu[0].price);

// JSON: text ⇄ object
const text = JSON.stringify(order);
console.log(text, JSON.parse(text).item);
