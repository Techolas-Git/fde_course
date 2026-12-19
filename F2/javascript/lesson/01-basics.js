// F2.02 · JavaScript for Python people. Run with:  node 01-basics.js

// 1. Variables: const (cannot be reassigned) and let (can change)
const city = "Kochi";
let temperature = 31;
temperature = temperature + 1;
console.log(city, temperature);

// 2. Types
console.log(typeof 42, typeof 3.5, typeof "hi", typeof true, typeof null, typeof undefined);

// 3. Template strings (like Python f-strings)
const name = "Arjun";
console.log(`Hello ${name}, it is ${temperature}°C in ${city}`);

// 4. Functions: the classic way and the arrow way
function addGst(price) {
  return price * 1.18;
}
const half = (n) => n / 2;
console.log(addGst(100), half(250));

// 5. == vs ===  (always use ===)
console.log(5 == "5", 5 === "5");
console.log(0 == "", 0 === "");

// 6. if / else
const marks = 72;
if (marks >= 80) {
  console.log("Distinction");
} else if (marks >= 60) {
  console.log("Pass");
} else {
  console.log("Try again");
}
